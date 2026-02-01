<h1>Defector Detector</h1>
<br>

<h2>Intro</h2>
<br>
<p>
Defector Detector is a computer vision prototype for detecting <b>missing inserts</b> in an injection moulding inspection workflow.
The system uses <b>Azure Custom Vision</b> object detection to locate defects with bounding boxes and confidence scores.
A <b>Flask</b> backend serves predictions to a browser based interface built with <b>HTML, CSS, and JavaScript</b>, and the system logs detections for reporting and dashboarding.
</p>
<br>

<h2>Disclaimer</h2>
<br>
<p>
<b>This project cannot be run.</b><br>
The trained Azure Custom Vision model and its prediction endpoint are no longer available, and the model iteration was not exported before the cloud resource was frozen.
Because inference depended on that cloud endpoint, the application cannot perform detection today without retraining a new model and reconfiguring the endpoint credentials.
</p>
<br>

<h2>Business problem</h2>
<br>
<p>
In injection moulding, a major quality issue is <b>missing inserts</b>. A part can appear acceptable but still be defective because a small insert is missing.
Manual inspection is <b>time consuming</b> and can lead to <b>human error</b>, especially when defects are small and inspection is repetitive.
This project automates insert inspection using computer vision to reduce human intervention and speed up defect detection.
</p>
<br>

<h2>Project goals</h2>
<br>
<ul>
  <li>Detect defects from <b>multiple objects</b> in a single image frame.</li>
  <li>Perform <b>real time</b> style detection with strong accuracy and high recall.</li>
  <li>Classify whether a product is <b>defective</b> or <b>working</b>.</li>
  <li>Use <b>bounding boxes</b> to localise defect regions clearly for operators.</li>
</ul>
<br>
<p>
The evaluation prioritises <b>recall</b> to reduce the chance of defective parts passing inspection.
</p>
<br>

<h2>Key assumptions</h2>
<br>
<ul>
  <li>Camera angle is consistent, designed for a conveyor belt inspection view.</li>
  <li>Background is consistent and clean, using a plain backdrop for stable detection.</li>
  <li>Products are not stacked and do not overlap heavily during inspection.</li>
  <li>Lighting conditions are stable and the camera capture quality is clear.</li>
</ul>
<br>

<h2>Solution overview</h2>
<br>
<ol>
  <li>Capture images of products under controlled conditions.</li>
  <li>Label images with bounding boxes using Azure Custom Vision tags.</li>
  <li>Train an object detection model in Azure Custom Vision.</li>
  <li>Deploy a Flask web application that calls the Custom Vision prediction API.</li>
  <li>Show detection results in a browser UI with bounding boxes and confidence scores.</li>
  <li>Log detections to a file for later reporting and dashboarding.</li>
</ol>
<br>

<h2>System architecture</h2>
<br>
<p>
The system follows a cloud model inference pattern:
</p>
<br>
<ol>
  <li>The browser captures an image frame from the camera feed.</li>
  <li>The frame is sent to the Flask backend.</li>
  <li>The backend forwards the image to the Azure Custom Vision prediction endpoint using the prediction key.</li>
  <li>The endpoint returns detected objects with bounding boxes and confidence scores.</li>
  <li>The backend returns results to the browser.</li>
  <li>The UI renders bounding boxes and labels in real time style updates.</li>
  <li>The backend logs detection outcomes to a structured log file for reporting.</li>
</ol>
<br>
<p>
Detection logs are used to support dashboard visualisation in Power BI using gauges for thresholds and a line chart for defect counts.
</p>
<br>

<h2>Data collection</h2>
<br>
<p>
The defect case used in this project is a <b>missing brass insert</b> on the product.
Images were captured in a controlled setup to improve dataset consistency:
</p>
<br>
<ul>
  <li>Tripod based camera setup</li>
  <li>Controlled lighting</li>
  <li>Plain background to reduce noise and false detections</li>
</ul>
<br>
<p>
The dataset consists of thousands of images collected, with a selected subset uploaded for labelling and training.
</p>
<br>

<h2>Data labelling</h2>
<br>
<p>
The object detection dataset uses three tags:
</p>
<br>
<ul>
  <li><code>product-piece</code> for the overall product region</li>
  <li><code>defect</code> for insert regions where the brass insert is missing</li>
  <li><code>non-defect</code> for insert regions where the brass insert is present</li>
</ul>
<br>
<p>
Bounding boxes are drawn tightly around target regions to minimise background noise and improve detection accuracy.
Low quality images and unclear frames are excluded from training.
</p>
<br>

<h2>Model training</h2>
<br>
<p>
The detector is trained using <b>Azure Custom Vision</b> object detection.
Custom Vision enables fast iteration on an object detection model to localise small regions such as inserts and defect areas.
A trained iteration is published to provide a prediction endpoint and key for application inference.
</p>
<br>

<h2>Model evaluation</h2>
<br>
<p>
Evaluation is performed using Azure Custom Vision metrics with a decision threshold of <b>50 percent</b> and overlap threshold of <b>20 percent</b>.
The model achieves the following overall results:
</p>
<br>
<ul>
  <li><b>Precision:</b> 85.2 percent</li>
  <li><b>Recall:</b> 89.9 percent</li>
  <li><b>mAP:</b> 84.6 percent</li>
</ul>
<br>
<p>
Recall by tag:
</p>
<br>
<ul>
  <li><b>Product Piece:</b> 83.0 percent</li>
  <li><b>Non Defects:</b> 94.6 percent</li>
  <li><b>Defects:</b> 85.7 percent</li>
</ul>
<br>

<h2>Deployment</h2>
<br>
<p>
The deployed application consists of:
</p>
<br>
<ul>
  <li>A Flask backend that sends captured images to the Custom Vision prediction endpoint</li>
  <li>A browser based UI that displays live camera input and renders detection bounding boxes</li>
  <li>A logging mechanism that writes detection outcomes for reporting</li>
</ul>
<br>

<p>
The repository structure:
</p>
<br>
<pre>
.
├─ static/
├─ templates/
├─ aiepconcept
├─ appv4
├─ defect_log
├─ receive_data.php
├─ tempCodeRunnerFile
├─ testing
└─ thres
</pre>
<br>

<p>
File and folder roles:
</p>
<br>
<ul>
  <li><b>appv4</b><br>Flask application entry point and backend inference workflow.</li>
  <li><b>templates/</b><br>HTML templates for the web interface.</li>
  <li><b>static/</b><br>Static assets such as CSS and JavaScript used by the interface.</li>
  <li><b>defect_log</b><br>Detection log output containing recorded defect events for reporting.</li>
  <li><b>thres</b><br>Stored threshold configuration values used by the application.</li>
  <li><b>receive_data.php</b><br>Endpoint script used for data receiving and integration support.</li>
  <li><b>testing</b><br>Testing notebook or script used for experimentation and validation.</li>
  <li><b>tempCodeRunnerFile</b><br>Editor generated temporary file.</li>
  <li><b>aiepconcept</b><br>Project concept artifact.</li>
</ul>
<br>

<h2>Additional features</h2>
<br>

<h3>Adjustable thresholds</h3>
<br>
<ul>
  <li>
    <b>Confidence threshold</b><br>
    Filters detections so only bounding boxes above the selected confidence score are displayed.
  </li>
  <li>
    <b>Non defect threshold</b><br>
    Counts how many <code>non-defect</code> detections appear within a <code>product-piece</code> region to decide if the product is classified as working.
    The threshold is adjustable to support different inspection setups.
  </li>
</ul>
<br>

<h3>Logging and dashboarding</h3>
<br>
<p>
Detection outcomes are logged to a file so inspection results can be reviewed later.
The logged data supports Power BI dashboarding using threshold gauges and defect count trends over time.
</p>
<br>

<h2>Limitations</h2>
<br>
<ul>
  <li>
    <b>Lighting and background sensitivity</b><br>
    Detection quality depends on stable lighting and a consistent background similar to training conditions.
  </li>
  <li>
    <b>Overlapping objects</b><br>
    Overlap between products reduces detection precision and can degrade classification accuracy.
  </li>
  <li>
    <b>Latency</b><br>
    The demo inference pipeline operates at approximately 2 seconds per frame.
  </li>
</ul>
<br>

<h2>Future improvements</h2>
<br>
<ul>
  <li>Retrain the model with a larger, more diverse dataset to improve robustness and defect precision.</li>
  <li>Export the model for offline or edge inference to remove dependency on a live cloud endpoint.</li>
  <li>Improve inference speed and reduce end to end latency for smoother real time inspection.</li>
  <li>Increase tolerance to lighting variation and background changes using stronger dataset diversity and augmentation.</li>
  <li>Improve operational integration such as automated rejection triggers based on defect detections.</li>
</ul>
<br>

<h2>Contributors</h2>
<br>
<ul>
  <li><b>Samuel Kosasih</b><br>Deployment and model export workflow, Azure Custom Vision training, web interface development, additional features, data augmentation.</li>
  <li><b>Marcus Teo Ming Xuan</b><br>Data collection, Azure Custom Vision training, labelling, additional features, documentation and report writing.</li>
  <li><b>Lee Yit Rhong Mattias</b><br>Deployment implementation, Azure Custom Vision training, labelling support.</li>
  <li><b>Ryan Yong</b><br>Azure Custom Vision training, testing and validation, labelling support, improvements, demo video support.</li>
  <li><b>Issac Lim</b><br>Azure Custom Vision training, labelling support, data augmentation.</li>
</ul>
<br>

<h2>Acknowledgements</h2>
<br>
<ul>
  <li>Microsoft Azure Custom Vision for object detection training, evaluation, and hosted prediction endpoints.</li>
  <li>Flask for the backend web server and API integration.</li>
  <li>Power BI for dashboarding and visualising defect logs.</li>
  <li>Course and project supervision that supported the development of this prototype.</li>
</ul>
<br>
