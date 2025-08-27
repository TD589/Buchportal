import json
import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

def send_push_to_topic(title, body, topic="all"):
    # 1. Lade Dienstkonto
    credentials = service_account.Credentials.from_service_account_file(
        "firebase-service-account.json",  # Name deiner JSON-Datei
        scopes=["https://www.googleapis.com/auth/firebase.messaging"]
    )

    credentials.refresh(Request())
    access_token = credentials.token

    # 2. Baue die Nachricht
    message = {
        "message": {
            "topic": topic,
            "notification": {
                "title": title,
                "body": body
            }
        }
    }

    # 3. Sende an Firebase HTTP v1 API
    response = requests.post(
        url="https://fcm.googleapis.com/v1/projects/DEIN_PROJECT_ID/messages:send",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; UTF-8"
        },
        data=json.dumps(message)
    )

    print(response.status_code, response.text)
