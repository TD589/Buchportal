import os
import firebase_admin
from firebase_admin import credentials, messaging

# Initialisiere Firebase nur einmal
if not firebase_admin._apps:
   # cred_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    cred_path = "/var/www/buchportal/firebase/firebase_service_account.json"
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

def send_push_notification(title, body, topic="all"):
    print("[DEBUG] ENV TEST:", os.getenv("GOOGLE_APPLICATION_CREDENTIALS"))

    print("[DEBUG] Funktion wurde aufgerufen")

    cred_path_debug = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    print("[DEBUG] CREDENTIAL PATH:", cred_path_debug)

    open("/tmp/push_debug.txt", "w").write("Push-Funktion wurde betreten\n")

    message = messaging.Message(
        notification=messaging.Notification(
            title=title,
            body=body
        ),
        data={
            "title": title,
            "body": body
        },
        android=messaging.AndroidConfig(
            priority="high"  # <-- Push direkt anzeigen
        ),
        topic=topic
    )

    response = messaging.send(message)
    print("[DEBUG] Push gesendet:", response)
    return response
