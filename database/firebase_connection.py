from pathlib import Path

import firebase_admin
from firebase_admin import credentials, firestore

from app_paths import data_path


# Firebase credentials stored outside the packaged application.
CREDENTIALS_PATH = data_path(
    Path("secrets") / "firebase-service-account.json"
)


def connect_firebase():
    """
    Connect to Firebase and return the Firestore client.
    """

    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(
            f"Firebase credentials not found: {CREDENTIALS_PATH}"
        )

    # Prevent Firebase from being initialized multiple times.
    if not firebase_admin._apps:

        firebase_credential = credentials.Certificate(
            str(CREDENTIALS_PATH)
        )

        firebase_admin.initialize_app(
            firebase_credential
        )

    return firestore.client()


if __name__ == "__main__":

    try:
        db = connect_firebase()

        print("Firebase connected successfully!")
        print("Firestore client initialized.")

    except Exception as error:

        print("Firebase connection failed.")
        print(f"Error: {error}")