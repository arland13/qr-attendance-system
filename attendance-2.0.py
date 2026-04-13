import cv2
from pyzbar.pyzbar import decode
from datetime import datetime, timedelta
import pandas as pd
import os
import time
import pygame

import gspread
from oauth2client.service_account import ServiceAccountCredentials

# ==============================
# GOOGLE SHEET CONFIG
# ==============================
SHEET_NAME = "attendance"
CREDS_FILE = r"C:\Users\gelsl\OneDrive\Desktop\Absen Coding\credentials.json"

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, scope)
client = gspread.authorize(creds)

spreadsheet = client.open(SHEET_NAME)

# ==============================
# CONFIG
# ==============================
FILE_NAME = r"C:\Users\gelsl\OneDrive\Desktop\Absen Coding\attendance.xlsx"

BEEP_SOUND = r"C:\Users\gelsl\OneDrive\Desktop\Absen Coding\beep-02.wav"
DUPLICATE_SOUND = r"C:\Users\gelsl\OneDrive\Desktop\Absen Coding\errorbuz.mp3"

pygame.mixer.init()

success_sound = pygame.mixer.Sound(BEEP_SOUND)
duplicate_sound = pygame.mixer.Sound(DUPLICATE_SOUND)

last_scan_time = 0
cooldown = 3  # seconds

# ==============================
# SHIFT + DATE LOGIC
# ==============================
def get_shift_and_date():
    now = datetime.now()
    hour = now.hour

    if 6 <= hour < 18:
        shift = "Day Shift"
        tanggal = now
    else:
        shift = "Night Shift"
        if hour < 6:
            tanggal = now - timedelta(days=1)
        else:
            tanggal = now

    return shift, tanggal.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S")

# ==============================
# DUPLICATE CHECK
# ==============================
def is_duplicate(nama, nik, shift, tanggal):
    try:
        sheet = spreadsheet.worksheet(shift)
        data = sheet.get_all_records()

        for row in data:
            if (
                str(row["Nama"]) == str(nama) and
                str(row["NIK"]) == str(nik) and
                str(row["Tanggal"]) == tanggal
            ):
                return True
        return False

    except Exception as e:
        print("Duplicate check error:", e)
        return False

# ==============================
# SAVE TO EXCEL
# ==============================
def save_to_gsheet(nama, nik, jabatan):
    shift, tanggal, jam = get_shift_and_date()

    try:
        sheet = spreadsheet.worksheet(shift)
    except:
        sheet = spreadsheet.add_worksheet(title=shift, rows="1000", cols="10")
        sheet.append_row(["Nama", "NIK", "Jabatan", "Tanggal", "Jam Absen"])

    # 🔒 Duplicate check
    if is_duplicate(nama, nik, shift, tanggal):
        return "DUPLICATE", shift

    # ✅ Insert data
    sheet.append_row([
        nama,
        str(nik),
        jabatan,
        tanggal,
        jam
    ])

    return "SUCCESS", shift

# ==============================
# CAMERA + UI
# ==============================
def scan_qr_continuous():
    global last_scan_time

    cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
    
    if not cap.isOpened():
        print("Camera 0 failed, trying camera 1...")
        cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("❌ No camera found")
        return

    display_text = "perlihatkan qr anda di kamera..."
    display_color = (0, 255, 0)

    while True:
        ret, frame = cap.read()

        for barcode in decode(frame):
            data = barcode.data.decode('utf-8')
            current_time = time.time()

            if current_time - last_scan_time > cooldown:
                last_scan_time = current_time

                try:
                    nama, nik, jabatan = data.split("|")

                    status, shift = save_to_gsheet(nama, nik, jabatan)

                    if status == "SUCCESS":
                        display_text = f"{nama} Berhasil Absensi"
                        display_color = (0, 255, 0)
                        success_sound.play()

                    elif status == "DUPLICATE":
                        display_text = f"{nama} Sudah Absen "
                        display_color = (0, 0, 255)
                        duplicate_sound.play()

                except:
                    display_text = "Invalid QR!"
                    display_color = (0, 0, 255)

        # Display text on screen
        cv2.putText(frame, display_text, (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    display_color, 2)

        cv2.imshow("Attendance Scanner", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

# ==============================
# MAIN
# ==============================
def main():
    print("System Ready. Press ESC to exit.")
    scan_qr_continuous()

if __name__ == "__main__":
    main()