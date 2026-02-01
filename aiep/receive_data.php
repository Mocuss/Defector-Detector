<?php
header("Access-Control-Allow-Origin: *"); // Allow CORS
header("Content-Type: application/json");

if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    // Extract POST data
    $current_defective_count = $_POST['current_defective_count'];
    $confidence_threshold = $_POST['confidence_threshold'];
    $non_defect_threshold = $_POST['non_defect_threshold'];

    // Define CSV file path
    $file = 'C:\Users\matti\Downloads\aiep\aiep\defect_log.csv';

    // Check if the file exists
    $file_exists = file_exists($file);

    // Open the file in append mode
    $handle = fopen($file, 'a');

    if ($handle) {
        // If the file doesn't exist, add a header row
        if (!$file_exists) {
            fputcsv($handle, ['Defective Count', 'Confidence Threshold', 'Non-Defect Threshold', 'Date', 'Time']);
        }

        // Get the current date and time
        $current_date = date('Y-m-d'); // Format: YYYY-MM-DD
        $current_time = date('H:i:s'); // Format: HH:MM:SS

        // Write the data to the CSV file with separate date and time columns
        fputcsv($handle, [
            $current_defective_count,
            $confidence_threshold,
            $non_defect_threshold,
            $current_date,
            $current_time
        ]);

        fclose($handle);

        // Respond with success
        echo json_encode(["status" => "success", "message" => "Data saved to CSV"]);
    } else {
        echo json_encode(["status" => "error", "message" => "Unable to open file"]);
    }
} else {
    echo json_encode(["status" => "error", "message" => "Invalid request method"]);
}
?>
