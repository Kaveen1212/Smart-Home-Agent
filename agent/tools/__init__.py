from typing import List
from langchain_core.tools import BaseTool
from agent.tools.light_controler import (
    get_led_status,
    change_led_status,
    get_lobby_led_status,
    change_lobby_led_status
)
from agent.tools.curtain_controler import (
    get_curtain_status,
    control_curtain,
    set_curtain_position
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
        # Firebase database tools
        firebase_get,
        firebase_set,
        firebase_update,
        firebase_push,
        firebase_delete
    ]

__all__ = ["get_tools"]