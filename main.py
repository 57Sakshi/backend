import os
import cv2
import numpy as np
import datetime
import threading
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO

# ---------------------------------------------------------------------
# ✔ MODEL PATH — copy your best.pt into Backend/model/best.pt
# ---------------------------------------------------------------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "best.pt")

# ---------------------------------------------------------------------
# ✔ Load YOLO Model
# ---------------------------------------------------------------------
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model not found at {MODEL_PATH}")

model = YOLO(MODEL_PATH)
print("✅ YOLO model loaded successfully!")

# ---------------------------------------------------------------------
# ✔ FastAPI setup
# ---------------------------------------------------------------------
app = FastAPI()

# Allow frontend (HTML/JS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------
# ✔ EMAIL CONFIGURATION
# ---------------------------------------------------------------------
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_ADDRESS = "yourgmail@gmail.com"       # ← Replace with your Gmail
EMAIL_PASSWORD = "yourapppassword"          # ← Replace with App Password (no spaces!)

# Stores user emails and last active datetime
last_active = {}

def send_email(to_email, subject, message):
    """Send email to the user"""
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(message, "plain"))

        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
        server.quit()

        print(f"✅ Email sent to {to_email}!")

    except Exception as e:
        print(f"❌ Error sending email to {to_email}: {e}")

# ---------------------------------------------------------------------
# ✔ Predict API (Camera Image Upload)
# ---------------------------------------------------------------------
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # Read image as bytes
    image_bytes = await file.read()
    image_array = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    # Run YOLO
    results = model.predict(img, conf=0.25)

    detections = []
    for box in results[0].boxes:
        cls = int(box.cls[0])
        label = model.names[cls]
        conf = float(box.conf[0])
        detections.append({"label": label, "confidence": conf})

    return {"detections": detections}

# ---------------------------------------------------------------------
# ✔ User login API to store email and update last active
# ---------------------------------------------------------------------
@app.post("/login")
async def login(email: str):
    """Store user email and update last active timestamp"""
    last_active[email] = datetime.datetime.now()
    return {"message": f"✅ {email} logged in and last active updated."}

# ---------------------------------------------------------------------
# ✔ Background thread to check inactivity
# ---------------------------------------------------------------------
def check_inactive_users():
    while True:
        now = datetime.datetime.now()
        for email, last_time in list(last_active.items()):
            difference = now - last_time
            if difference.total_seconds() >= 60:  # 24 hours
                send_email(
                    email,
                    "Please update today's plastic usage 💚",
                    "Hi! We noticed you haven't updated your daily plastic usage.\n"
                    "Please open the website and enter today's value.\n"
                    "- Your Plastic Tracker 🌍"
                )
                # Reset last active to now to avoid multiple emails
                last_active[email] = now
        time.sleep(3600)  # check every hour

# Start background thread
threading.Thread(target=check_inactive_users, daemon=True).start()
