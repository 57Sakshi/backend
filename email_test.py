import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ----- Your Gmail config -----
EMAIL_ADDRESS = "ackrishna6@gmail.com"       # ← your Gmail
EMAIL_PASSWORD = "rrofsxcjoisrsryh"          # ← App password (no spaces!)

# ----- Email details -----
to_email = "varshinimadival@gmail.com"            # ← the email you want to send to
subject = "Test Email from Plastic Tracker 💚"
message = "Please update today's plastic usage 💚."

try:
    msg = MIMEMultipart()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(message, "plain"))

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
    server.quit()

    print(f"✅ Email sent successfully to {to_email}!")

except Exception as e:
    print(f"❌ Error sending email: {e}")
