import smtplib
from email.message import EmailMessage

EMAIL = "your_email@gmail.com"
PASSWORD = "your_app_password"

def send_email(to, subject, body):
    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = to

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL, PASSWORD)
            smtp.send_message(msg)
            print(f"📬 Email sent to {to}")
    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")
