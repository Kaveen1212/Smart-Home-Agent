from langchain_core.tools import tool
import sys
import os
import json

# Add parent directory to path to import firebase_config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from firebase_config import get_data, set_data, update_data, push_data, delete_data

@tool
def firebase_get(path: str) -> str:
    """
    Get data from Firebase Realtime Database at a specific path.

    Args:
        path (str): The path in Firebase database (e.g., "/lights", "/devices/light1", "/users/user123")

    Returns:
        str: JSON string of the data at that path, or an error message

    Examples:
        - firebase_get("/lights") - Get all lights data
        - firebase_get("/lights/light1") - Get specific light data
        - firebase_get("/devices") - Get all devices
    """
    try:
        data = get_data(path)

        if data is None:
            return f"No data found at path: {path}"

        # Convert to JSON for readability
        if isinstance(data, (dict, list)):
            return json.dumps(data, indent=2)
        else:
            return str(data)

    except Exception as e:
        return f"Error getting data from Firebase at path '{path}': {str(e)}"

@tool
def firebase_set(path: str, data: str) -> str:
    """
    Set (overwrite) data at a specific path in Firebase Realtime Database.
    This will completely replace existing data at that path.

    Args:
        path (str): The path in Firebase database (e.g., "/lights/light5", "/settings/theme")
        data (str): JSON string of the data to set. Must be valid JSON.

    Returns:
        str: Success or error message

    Examples:
        - firebase_set("/lights/light5", '{"name": "Garden Light", "status": false, "brightness": 100}')
        - firebase_set("/settings/temperature", '{"value": 22, "unit": "celsius"}')
    """
    try:
        # Parse the JSON string
        try:
            parsed_data = json.loads(data)
        except json.JSONDecodeError:
            return f"Error: Invalid JSON data provided. Please provide valid JSON string."

        # Set data in Firebase
        set_data(path, parsed_data)

        return f"Successfully set data at path: {path}"

    except Exception as e:
        return f"Error setting data in Firebase at path '{path}': {str(e)}"

@tool
def firebase_update(path: str, data: str) -> str:
    """
    Update specific fields at a path in Firebase Realtime Database.
    This will only update the provided fields, keeping other fields intact.

    Args:
        path (str): The path in Firebase database (e.g., "/lights/light1", "/users/user123")
        data (str): JSON string with fields to update. Must be valid JSON object (dict).

    Returns:
        str: Success or error message

    Examples:
        - firebase_update("/lights/light1", '{"status": true}')
        - firebase_update("/lights/light2", '{"brightness": 75, "status": false}')
        - firebase_update("/settings", '{"theme": "dark", "language": "en"}')
    """
    try:
        # Parse the JSON string
        try:
            parsed_data = json.loads(data)
        except json.JSONDecodeError:
            return f"Error: Invalid JSON data provided. Please provide valid JSON string."

        # Ensure it's a dictionary for update operation
        if not isinstance(parsed_data, dict):
            return f"Error: Update data must be a JSON object (dictionary), not {type(parsed_data).__name__}"

        # Update data in Firebase
        update_data(path, parsed_data)

        return f"Successfully updated data at path: {path}"

    except Exception as e:
        return f"Error updating data in Firebase at path '{path}': {str(e)}"

@tool
def firebase_push(path: str, data: str) -> str:
    """
    Push new data to Firebase Realtime Database with an auto-generated unique key.
    Useful for creating lists or collections of items.

    Args:
        path (str): The path in Firebase database (e.g., "/logs", "/messages", "/events")
        data (str): JSON string of the data to push. Must be valid JSON.

    Returns:
        str: Success message with the auto-generated key, or error message

    Examples:
        - firebase_push("/logs", '{"action": "light_on", "timestamp": "2025-01-19", "user": "admin"}')
        - firebase_push("/messages", '{"text": "Hello", "sender": "user1"}')
        - firebase_push("/events", '{"type": "motion_detected", "location": "living_room"}')
    """
    try:
        # Parse the JSON string
        try:
            parsed_data = json.loads(data)
        except json.JSONDecodeError:
            return f"Error: Invalid JSON data provided. Please provide valid JSON string."

        # Push data to Firebase
        new_key = push_data(path, parsed_data)

        return f"Successfully pushed data to path: {path}. New key: {new_key}"

    except Exception as e:
        return f"Error pushing data to Firebase at path '{path}': {str(e)}"

@tool
def firebase_delete(path: str) -> str:
    """
    Delete data at a specific path in Firebase Realtime Database.
    Use with caution as this permanently removes data.

    Args:
        path (str): The path in Firebase database to delete (e.g., "/lights/light5", "/logs/old_log")

    Returns:
        str: Success or error message

    Examples:
        - firebase_delete("/lights/light5") - Delete a specific light
        - firebase_delete("/logs/log123") - Delete a specific log entry
        - firebase_delete("/temp_data") - Delete temporary data
    """
    try:
        # Delete data from Firebase
        delete_data(path)

        return f"Successfully deleted data at path: {path}"

    except Exception as e:
        return f"Error deleting data from Firebase at path '{path}': {str(e)}"
