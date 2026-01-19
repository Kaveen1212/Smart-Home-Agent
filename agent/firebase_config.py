import firebase_admin
from firebase_admin import credentials, db
import os
from dotenv import load_dotenv

load_dotenv()

# Firebase configuration from environment variables
firebase_config = {
    "apiKey": os.getenv("HOME_API_BASE"),
    "authDomain": os.getenv("authDomain"),
    "databaseURL": os.getenv("databaseURL"),
    "projectId": os.getenv("projectId"),
    "storageBucket": os.getenv("storageBucket"),
    "messagingSenderId": os.getenv("messagingSenderId"),
    "appId": os.getenv("appId"),
    "measurementId": os.getenv("measurementId")
}

# Initialize Firebase Admin SDK
def initialize_firebase():
    """
    Initialize Firebase Admin SDK with service account credentials.
    Uses the firebase-serviceAccountKey.json file in the project root.
    """
    if not firebase_admin._apps:
        try:
            # Get the path to the service account key file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            service_account_path = os.path.join(project_root, "firebase-serviceAccountKey.json")

            # Check if file exists
            if not os.path.exists(service_account_path):
                raise FileNotFoundError(
                    f"Service account key file not found at {service_account_path}"
                )

            # Initialize with service account credentials
            cred = credentials.Certificate(service_account_path)

            firebase_admin.initialize_app(cred, {
                'databaseURL': firebase_config["databaseURL"]
            })
            print(f"Firebase initialized successfully with service account")
            print(f"Database URL: {firebase_config['databaseURL']}")
        except Exception as e:
            print(f"Error initializing Firebase: {e}")
            raise

def get_database_ref(path="/"):
    """
    Get a reference to a specific path in the Firebase Realtime Database.

    Args:
        path (str): The path in the database (e.g., "/devices", "/lights/1")

    Returns:
        Reference: Firebase database reference
    """
    return db.reference(path)

def get_data(path="/"):
    """
    Get data from a specific path in Firebase Realtime Database.

    Args:
        path (str): The path to retrieve data from

    Returns:
        dict/list/str: The data at the specified path
    """
    ref = get_database_ref(path)
    return ref.get()

def set_data(path, data):
    """
    Set data at a specific path in Firebase Realtime Database.
    This will overwrite existing data at the path.

    Args:
        path (str): The path to set data at
        data: The data to set (dict, list, str, int, etc.)

    Returns:
        bool: True if successful
    """
    ref = get_database_ref(path)
    ref.set(data)
    return True

def update_data(path, data):
    """
    Update data at a specific path in Firebase Realtime Database.
    This will only update the specified fields, keeping other fields intact.

    Args:
        path (str): The path to update data at
        data (dict): The data to update

    Returns:
        bool: True if successful
    """
    ref = get_database_ref(path)
    ref.update(data)
    return True

def push_data(path, data):
    """
    Push new data to a specific path in Firebase Realtime Database.
    This creates a new child with an auto-generated key.

    Args:
        path (str): The path to push data to
        data: The data to push

    Returns:
        str: The auto-generated key
    """
    ref = get_database_ref(path)
    new_ref = ref.push(data)
    return new_ref.key

def delete_data(path):
    """
    Delete data at a specific path in Firebase Realtime Database.

    Args:
        path (str): The path to delete

    Returns:
        bool: True if successful
    """
    ref = get_database_ref(path)
    ref.delete()
    return True
