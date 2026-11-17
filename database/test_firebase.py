from database.firebase_connection import connect_firebase
from datetime import datetime, timezone


def test_firestore():
    db = connect_firebase()

    collection = db.collection("system_tests")
    document = collection.document("connection_test")

    try:
        # 1. Write test data
        test_data = {
            "project": "ParkVision-AI",
            "status": "Connected",
            "tested_at": datetime.now(timezone.utc).isoformat()
        }

        document.set(test_data)
        print("1. Firestore write successful.")

        # 2. Read test data
        result = document.get()

        if result.exists:
            print("2. Firestore read successful.")
            print("Project:", result.to_dict()["project"])
        else:
            raise RuntimeError("Test document was not found.")

        # 3. Delete test data
        document.delete()
        print("3. Firestore delete successful.")

        print("\nAll Firestore tests passed!")

    except Exception as error:
        print("\nFirestore test failed:", error)
        raise


if __name__ == "__main__":
    test_firestore()