# QR Code Attendance System with Google Sheets

A Python-based automated attendance system that scans QR codes via webcam and logs data in real-time to Google Sheets. The system automatically categorizes attendance into shifts based on the scan time.

## 🚀 Key Features
*   **Real-time QR Scanning:** Uses OpenCV and Pyzbar for fast detection.
*   **Google Sheets Integration:** Synchronizes data instantly to the cloud.
*   **Smart Shift Logic:** Automatically separates logs into "Day Shift" or "Night Shift" worksheets.
*   **Duplicate Prevention:** Prevents users from checking in multiple times within the same day and shift.
*   **Audio Feedback:** Distinct sound alerts for successful check-ins and duplicate errors.
*   **Live UI:** Displays user names and status overlays directly on the camera feed.

## 🛠️ Prerequisites
Install the required libraries using pip:
```bash
pip install opencv-python pyzbar pandas pygame gspread oauth2client
```
*Note: Ensure the [ZBar library](https://sourceforge.net) is installed on your OS for Pyzbar to function.*

## 📋 Google Sheets API Setup
1.  Go to the [Google Cloud Console](https://google.com).
2.  Enable the **Google Drive API** and **Google Sheets API**.
3.  Create a **Service Account**, download the JSON key file, and rename it to `credentials.json`.
4.  Create a new Spreadsheet named `attendance`.
5.  **Crucial:** Share the spreadsheet with the email address found in your `credentials.json` (set as Editor).

## 📂 QR Code Format
The system expects QR data as a string separated by pipes (`|`):
`Name|NIK|Position`

**Example:** `John Doe|19920801|IT Support`

## ⚙️ Configuration
Update these paths in the script before running:
*   `CREDS_FILE`: Path to your Google `credentials.json`.
*   `BEEP_SOUND`: Path to your success sound file (`.wav`).
*   `DUPLICATE_SOUND`: Path to your error/duplicate sound file (`.mp3`).

## 🖥️ How to Use
1.  Run the application: `python main.py`.
2.  Present your QR code to the camera.
3.  The system validates the identity and checks for existing logs.
4.  If valid, data is appended to the correct shift worksheet.
5.  Press `ESC` to close the camera and exit.

## 🕒 Shift Logic
*   **Day Shift:** 06:00 to 17:59 (Current date).
*   **Night Shift:** 18:00 to 05:59 (If scanned before 6 AM, the record is attributed to the previous calendar day).
