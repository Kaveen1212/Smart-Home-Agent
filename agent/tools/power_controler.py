from langchain_core.tools import tool
import sys
import os

# Add parent directory to path to import firebase_config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from firebase_config import get_data, update_data

@tool
def get_power_monitor_status() -> str:
    """
    Returns the current power/current monitoring data from Firebase Realtime Database (/ct_monitor path).
    Shows current_amps, last_updated, and previous_amps values.
    No argument is required for this function.
    """
    try:
        # Get current monitor data from Firebase
        ct_data = get_data("/ct_monitor")

        if ct_data is None:
            return "No current monitor data found in the database at /ct_monitor path."

        # Extract current monitor information
        current_amps = ct_data.get("current_amps", 0)
        last_updated = ct_data.get("last_updated", "unknown")
        previous_amps = ct_data.get("previous_amps", 0)

        response = f"""Current Monitor Status:
- Current Amps: {current_amps} A
- Previous Amps: {previous_amps} A
- Last Updated: {last_updated}"""

        return response

    except Exception as e:
        return f"Error getting current monitor status from Firebase: {str(e)}"

@tool
def update_power_monitor(current_amps: float) -> str:
    """
    Updates the current_amps value in the power monitor at Firebase /ct_monitor path.
    Also moves current_amps to previous_amps and updates last_updated timestamp.

    Args:
        current_amps (float): The current amperage reading (e.g., 5.2, 10.5)

    Returns:
        str: Success or error message
    """
    try:
        # Get current data to preserve previous value
        ct_data = get_data("/ct_monitor")

        if ct_data is not None:
            old_current = ct_data.get("current_amps", 0)
        else:
            old_current = 0

        # Get current timestamp
        import time
        timestamp = int(time.time())

        # Update the monitor data
        update_data("/ct_monitor", {
            "current_amps": current_amps,
            "previous_amps": old_current,
            "last_updated": timestamp
        })

        return f"Successfully updated power monitor: Current={current_amps}A, Previous={old_current}A"

    except Exception as e:
        return f"Error updating power monitor: {str(e)}"

@tool
def check_power_change() -> str:
    """
    Checks if there has been a significant change in power consumption.
    Compares current_amps with previous_amps and reports the difference.
    No argument is required for this function.

    Returns:
        str: Power change analysis
    """
    try:
        # Get current monitor data
        ct_data = get_data("/ct_monitor")

        if ct_data is None:
            return "No current monitor data found in the database."

        current_amps = ct_data.get("current_amps", 0)
        previous_amps = ct_data.get("previous_amps", 0)

        # Calculate change
        change = current_amps - previous_amps
        percent_change = (change / previous_amps * 100) if previous_amps != 0 else 0

        if change > 0:
            trend = "increased"
            sign = "+"
        elif change < 0:
            trend = "decreased"
            sign = ""
        else:
            trend = "remained stable"
            sign = ""

        response = f"""Power Consumption Analysis:
- Current: {current_amps} A
- Previous: {previous_amps} A
- Change: {sign}{change:.2f} A ({sign}{percent_change:.1f}%)
- Trend: Power consumption has {trend}"""

        return response

    except Exception as e:
        return f"Error checking power change: {str(e)}"

@tool
def reset_power_monitor() -> str:
    """
    Resets the power monitor values to 0 in Firebase /ct_monitor path.
    Sets current_amps and previous_amps to 0, updates timestamp.
    No argument is required for this function.

    Returns:
        str: Success or error message
    """
    try:
        import time
        timestamp = int(time.time())

        # Reset monitor data
        update_data("/ct_monitor", {
            "current_amps": 0,
            "previous_amps": 0,
            "last_updated": timestamp
        })

        return "Successfully reset power monitor. All values set to 0."

    except Exception as e:
        return f"Error resetting power monitor: {str(e)}"
