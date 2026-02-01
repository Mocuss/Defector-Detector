from flask import Flask, render_template, Response, request, jsonify
import cv2
import requests
import threading

app = Flask(__name__)

# OpenCV Video Capture
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("Error: Could not open camera.")
    exit()

# Microsoft Custom Vision API endpoint and credentials
PREDICTION_ENDPOINT = "https://southeastasia.api.cognitive.microsoft.com/customvision/v3.0/Prediction"
PREDICTION_KEY = "eb8a471c995744cfa2931630ed301b47"
PROJECT_ID = "6aceb29a-32ab-4db4-995e-ef837b04b0ca"
PUBLISHED_NAME = "Iteration4"

# API URL
prediction_url = f"{PREDICTION_ENDPOINT}/{PROJECT_ID}/detect/iterations/{PUBLISHED_NAME}/image"

# WAMP server endpoint
WAMP_SERVER_URL = "http://localhost/receive_data.php"

# Thresholds for non-defect parts and sensitivity
CONFIDENCE_THRESHOLD = 0.94
NON_DEFECT_THRESHOLD = 4

# Lock for thread safety
lock = threading.Lock()

# Current defective count
current_defective_count = 0
last_sent_count = 0


def send_to_wamp_server(count, confidence, non_defect):
    """Send data to the WAMP server"""
    payload = {
        "current_defective_count": count,
        "confidence_threshold": confidence,
        "non_defect_threshold": non_defect
    }
    try:
        response = requests.post(WAMP_SERVER_URL, data=payload)
        if response.status_code == 200:
            print("Data sent successfully to WAMP server.")
        else:
            print(f"Failed to send data to WAMP server. Status code: {response.status_code}")
    except Exception as e:
        print(f"Error sending data to WAMP server: {e}")

def analyze_frame(frame):
    """Send the frame to the Microsoft Custom Vision API for analysis"""
    _, buffer = cv2.imencode('.jpg', frame)
    headers = {
        'Content-Type': 'application/octet-stream',
        'Prediction-Key': PREDICTION_KEY
    }
    response = requests.post(prediction_url, headers=headers, data=buffer.tobytes())
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error: {response.status_code}")
        return None


def generate_frames():
    """Continuously capture video frames and apply real-time object detection"""
    global current_defective_count, last_sent_count

    while True:
        with lock:
            success, frame = camera.read()
            if not success:
                break

        # Send frame to API for analysis
        analysis_result = analyze_frame(frame)

        if analysis_result:
            predictions = analysis_result.get('predictions', [])
            product_pieces = []
            defective_detected = False
            current_defective_count = 0

            # Group predictions by product piece
            for prediction in predictions:
                if prediction['tagName'] == "product piece" and prediction['probability'] > CONFIDENCE_THRESHOLD:
                    bounding_box = prediction['boundingBox']
                    product_pieces.append({
                        'bounding_box': bounding_box,
                        'non_defect_count': 0
                    })

            # Analyze each product piece
            for product in product_pieces:
                product_defective = False
                product_box = product['bounding_box']
                px = int(product_box['left'] * frame.shape[1])
                py = int(product_box['top'] * frame.shape[0])
                pw = int(product_box['width'] * frame.shape[1])
                ph = int(product_box['height'] * frame.shape[0])

                # Check parts within the product piece
                for prediction in predictions:
                    if prediction['probability'] > 0.5:
                        tag_name = prediction['tagName']
                        bbox = prediction['boundingBox']
                        bx = int(bbox['left'] * frame.shape[1])
                        by = int(bbox['top'] * frame.shape[0])
                        bw = int(bbox['width'] * frame.shape[1])
                        bh = int(bbox['height'] * frame.shape[0])

                        # Check if the part is inside the product piece
                        if px <= bx <= px + pw and py <= by <= py + ph:
                            if tag_name == "non-defect":
                                product['non_defect_count'] += 1
                                cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (0, 255, 0), 2)
                                cv2.putText(frame, f"Non-Defect ({prediction['probability']:.2f})",
                                            (bx, by - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                            elif tag_name == "defect":
                                product_defective = True
                                cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (0, 0, 255), 2)
                                cv2.putText(frame, f"Defect ({prediction['probability']:.2f})",
                                            (bx, by - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)


                # Final classification for the product piece
                if product['non_defect_count'] < NON_DEFECT_THRESHOLD:
                    defective_detected = True
                    current_defective_count += 1
                    cv2.rectangle(frame, (px, py), (px + pw, py + ph), (0, 0, 255), 2)
                    cv2.putText(frame, "Defective Product", (px, py - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                else:
                    cv2.rectangle(frame, (px, py), (px + pw, py + ph), (255, 255, 0), 2)
                    cv2.putText(frame, "Non-Defective Product", (px, py - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

            # Add global notification if any defective product is detected
            if defective_detected:
                cv2.putText(frame, "Defective Product Detected", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            # Send data to WAMP server only if the count has changed
            if current_defective_count != last_sent_count:
                send_to_wamp_server(current_defective_count, CONFIDENCE_THRESHOLD, NON_DEFECT_THRESHOLD)
                last_sent_count = current_defective_count

        # Encode frame as JPEG and yield for streaming
        _, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


@app.route('/')
def index():
    """Render the home page with sliders"""
    return render_template('index.html')

@app.route('/update_thresholds', methods=['POST'])
def update_thresholds():
    """Update the thresholds based on the slider input"""
    global CONFIDENCE_THRESHOLD, NON_DEFECT_THRESHOLD
    data = request.get_json()
    CONFIDENCE_THRESHOLD = data.get('confidence', 0.94)
    NON_DEFECT_THRESHOLD = data.get('non_defect', 4)
    return jsonify({"success": True, "confidence": CONFIDENCE_THRESHOLD, "non_defect": NON_DEFECT_THRESHOLD})

@app.route('/get_defect_count', methods=['GET'])
def get_defect_count():
    """Fetch the current and total defect counts"""
    return jsonify({"current_defective_count": current_defective_count})



@app.route('/video_feed')
def video_feed():
    """Stream video feed with real-time object detection"""
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(debug=True, threaded=True)
