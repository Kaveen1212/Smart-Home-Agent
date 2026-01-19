from langchain_core.tools import tool
from dotenv import load_dotenv
import os
import sys

# Add parent directory to path to import firebase_config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from firebase_config import get_data, set_data, update_data

load_dotenv()

@tool
def get_led_status() -> str:
    """
    Returns the current status of all LEDs from Firebase Realtime Database (/LEDs path).
    No argument is required for this function.
    """
    try:
        # Get all LEDs data from Firebase
        leds_data = get_data("/LEDs")

        if leds_data is None:
            return "No LEDs found in the database at /LEDs path."

        # Format the response
        status_messages = []
        for led_key, led_value in leds_data.items():
            # LED value: 0 = OFF, 1 = ON
            status = "ON" if led_value == 1 else "OFF"
            status_messages.append(f"{led_key}: {status} (value: {led_value})")

        return "Current LED Status:\n" + "\n".join(status_messages)

    except Exception as e:
        return f"Error getting LED status from Firebase: {str(e)}"

@tool
def change_led_status(led_number: int, led_on: bool) -> str:
    """
    Turns a LED on or off in Firebase Realtime Database and returns the status response.
    Updates the value at /LEDs/LEDX where X is the LED number.

    Args:
        led_number (int): The selected LED number (e.g., 1, 2, 3, 4)
        led_on (bool): A boolean value to set the status, True to turn ON (1) and False to turn OFF (0)
    """
    try:
        # Path for the specific LED
        led_path = f"/LEDs/LED{led_number}"

        # Convert boolean to integer (0 or 1)
        led_value = 1 if led_on else 0

        # Set the LED value in Firebase
        set_data(led_path, led_value)

        action = "turned ON" if led_on else "turned OFF"
        return f"Successfully {action} LED{led_number} (set to {led_value})"

    except Exception as e:
        return f"Error changing LED{led_number} status in Firebase: {str(e)}"

@tool
def get_lobby_led_status() -> str:
    """
    Returns the current status of LOBBY LEDs from Firebase Realtime Database.
    No argument is required for this function.
    """
    try:
        # Get LOBBY LEDs data from Firebase
        lobby_leds = get_data("/LEDs")

        if lobby_leds is None:
            return "No LOBBY LEDs found in the database."

        # Filter only LOBBY_LED entries
        status_messages = []
        for led_key, led_value in lobby_leds.items():
            if "LOBBY" in led_key or "LOBBY2" in led_key:
                status = "ON" if led_value == 1 else "OFF"
                status_messages.append(f"{led_key}: {status} (value: {led_value})")

        if not status_messages:
            return "No LOBBY LEDs found in the database."

        return "Current LOBBY LED Status:\n" + "\n".join(status_messages)

    except Exception as e:
        return f"Error getting LOBBY LED status from Firebase: {str(e)}"

@tool
def change_lobby_led_status(lobby_led_number: int, led_on: bool) -> str:
    """
    Turns a LOBBY LED on or off in Firebase Realtime Database.

    Args:
        lobby_led_number (int): The LOBBY LED number (1 or 2 for LOBBY_LED1, LOBBY_LED2)
        led_on (bool): A boolean value to set the status, True to turn ON (1) and False to turn OFF (0)
    """
    try:
        # Path for the specific LOBBY LED
        led_path = f"/LEDs/LOBBY_LED{lobby_led_number}"

        # Convert boolean to integer (0 or 1)
        led_value = 1 if led_on else 0

        # Set the LED value in Firebase
        set_data(led_path, led_value)

        action = "turned ON" if led_on else "turned OFF"
        return f"Successfully {action} LOBBY_LED{lobby_led_number} (set to {led_value})"

    except Exception as e:
        return f"Error changing LOBBY_LED{lobby_led_number} status in Firebase: {str(e)}"