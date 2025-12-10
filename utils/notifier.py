import os
import requests
from dotenv import load_dotenv

load_dotenv()

CHANNEL_URL = os.getenv("NOTIFYRUN_CHANNEL")


def send_notification(message: str):
    if not CHANNEL_URL:
        print("No se encontró NOTIFYRUN_CHANNEL en el .env")
        return

    try:
        requests.post(CHANNEL_URL, data=message)
        print("Notificación enviada:", message)
    except Exception as e:
        print("Error enviando notificación:", e)
