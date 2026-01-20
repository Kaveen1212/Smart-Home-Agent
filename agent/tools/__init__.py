from typing import List
from langchain_core.tools import BaseTool
from agent.tools.light_controler import (
    get_led_status,
    change_led_status,
    get_lobby_led_status,
    change_lobby_led_status
)
from agent.tools.curturn_controler import (
    get_curtain_status,
    control_curtain,
    set_curtain_position,
    set_curtain_state
)
from agent.tools.power_controler import (
    get_power_monitor_status,
    update_power_monitor,
    check_power_change,
    reset_power_monitor
)
from agent.tools.firebase_tools import (
    firebase_get,
    firebase_set,
    firebase_update,
    firebase_push,
    firebase_delete
)

def get_tools() -> List[BaseTool]:
    return [
        # LED control tools
        get_led_status,
        change_led_status,
        get_lobby_led_status,
        change_lobby_led_status,
        # Curtain control tools
        get_curtain_status,
        control_curtain,
        set_curtain_position,
        set_curtain_state,
        # Power monitoring tools
        get_power_monitor_status,
        update_power_monitor,
        check_power_change,
        reset_power_monitor,
        # Firebase database tools
        firebase_get,
        firebase_set,
        firebase_update,
        firebase_push,
        firebase_delete
    ]

__all__ = ["get_tools"]