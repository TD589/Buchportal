import os
import firebase_admin
from firebase_admin import credentials, messaging

# Initialisiere Firebase nur einmal
def _init_firebase():
    if not firebase_admin._apps:
        cred_path = "/var/www/buchportal/firebase/firebase_service_account.json"
        if not os.path.exists(cred_path):
            raise FileNotFoundError(f"Firebase config not found: {cred_path}")
        cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(cred)

def send_push_notification(title, body, topic="all"):
    _init_firebase()  # Initialisiere Firebase nur bei Bedarf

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
