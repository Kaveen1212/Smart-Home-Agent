from langchain_core.tools import tool
import sys
import os

# Add parent directory to path to import firebase_config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from firebase_config import get_data, set_data, update_data

@tool
def get_curtain_status() -> str:
    """
    Returns the current status of the curtain from Firebase Realtime Database (/curtain path).
    Shows state, status, command, position, and actual values.
    No argument is required for this function.
    """
    try:
        # Get curtain data from Firebase
        curtain_data = get_data("/curtain")

        if curtain_data is None:
            return "No curtain data found in the database at /curtain path."

        # Extract curtain information
        actual = curtain_data.get("actual", 0)
        cmd = curtain_data.get("cmd", "unknown")
        position = curtain_data.get("position", 0)
        state = curtain_data.get("state", "unknown")
        status = curtain_data.get("status", "unknown")

        response = f"""Curtain Status:
- State: {state}
- Status: {status}
- Command: {cmd}
- Position: {position}%
- Actual: {actual}%"""

        return response

    except Exception as e:
        return f"Error getting curtain status from Firebase: {str(e)}"

@tool
def control_curtain(command: str) -> str:
    """
    Controls the curtain by sending a command to Firebase Realtime Database.
    Updates the 'cmd' field at /curtain path.

    Args:
        command (str): The command to send. Valid values are "open" or "close"

    Returns:
        str: Success or error message
    """
    try:
        # Validate command
        valid_commands = ["open", "close"]
        command_lower = command.lower()

        if command_lower not in valid_commands:
            return f"Error: Invalid command '{command}'. Valid commands are: open, close"

        # Update the cmd field in Firebase
        update_data("/curtain", {"cmd": command_lower})

        return f"Successfully sent command '{command_lower}' to curtain"

    except Exception as e:
        return f"Error controlling curtain: {str(e)}"

@tool
def set_curtain_position(position: int) -> str:
    """
    Sets the curtain position in Firebase Realtime Database.
    Updates the 'position' field at /curtain path.

    Args:
        position (int): The position value (0-100, where 0 is fully closed and 100 is fully open)

    Returns:
        str: Success or error message
    """
    try:
        # Validate position
        if position < 0 or position > 100:
            return "Error: Position must be between 0 and 100"

        # Update the position field in Firebase
        update_data("/curtain", {"position": position})

        return f"Successfully set curtain position to {position}%"

    except Exception as e:
        return f"Error setting curtain position: {str(e)}"

@tool
def set_curtain_state(state: str) -> str:
    """
    Sets the curtain state in Firebase Realtime Database.
    Updates the 'state' field at /curtain path.

    Args:
        state (str): The state to set. Valid values are "open", "closed", "opening", "closing"

    Returns:
        str: Success or error message
    """
    try:
        # Validate state
        valid_states = ["open", "closed", "opening", "closing"]
        state_lower = state.lower()

        if state_lower not in valid_states:
            return f"Error: Invalid state '{state}'. Valid states are: open, closed, opening, closing"

        # Update the state field in Firebase
        update_data("/curtain", {"state": state_lower})

        return f"Successfully set curtain state to '{state_lower}'"

    except Exception as e:
        return f"Error setting curtain state: {str(e)}"
