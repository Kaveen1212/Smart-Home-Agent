"""
Script to initialize sample lights in Firebase Realtime Database
Run this once to set up your smart home lights
"""

from agent.firebase_config import initialize_firebase, set_data
import datetime

def setup_sample_lights():
    """Create sample lights in Firebase database"""

    # Initialize Firebase
    initialize_firebase()

    # Sample lights data
    lights = {
        "light1": {
            "name": "Living Room Light",
            "status": False,
            "brightness": 100,
            "last_updated": str(datetime.datetime.now())
        },
        "light2": {
            "name": "Bedroom Light",
            "status": False,
            "brightness": 75,
            "last_updated": str(datetime.datetime.now())
        },
        "light3": {
            "name": "Kitchen Light",
            "status": False,
            "brightness": 100,
            "last_updated": str(datetime.datetime.now())
        },
        "light4": {
            "name": "Bathroom Light",
            "status": False,
            "brightness": 50,
            "last_updated": str(datetime.datetime.now())
        }
    }

    # Set lights in Firebase
    set_data("/lights", lights)

    print("✓ Successfully initialized lights in Firebase!")
    print("\nCreated lights:")
    for light_id, light_data in lights.items():
        print(f"  - {light_data['name']} ({light_id}): Status=OFF, Brightness={light_data['brightness']}%")

    print("\nYou can now control these lights using the FastAPI app!")
    print("Try commands like:")
    print("  - 'Turn on light 1'")
    print("  - 'What's the status of all lights?'")
    print("  - 'Set bedroom light brightness to 50%'")

if __name__ == "__main__":
    setup_sample_lights()
