import firebase_admin
from firebase_admin import credentials, firestore
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Firebase credentials location
CREDENTIALS_PATH = (
    PROJECT_ROOT / "secrets" / "firebase-service-account.json"
)


def connect_firebase():
    """Initialize Firebase and return Firestore client."""

    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(
            f"Firebase credentials not found: {CREDENTIALS_PATH}"
        )

    # Prevent duplicate Firebase initialization
    if not firebase_admin._apps:
        credential = credentials.Certificate(str(CREDENTIALS_PATH))
        firebase_admin.initialize_app(credential)

    # Connect to Firestore
    db = firestore.client()

    return db


if __name__ == "__main__":
    try:
        db = connect_firebase()
        print("Firebase connected successfully!")
        print("Firestore database is ready.")

    except Exception as error:
        print("Firebase connection failed.")
        print(f"Error: {error}")