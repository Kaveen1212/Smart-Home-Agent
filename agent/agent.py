from langchain_openai import ChatOpenAI
from agent.tools import get_tools
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

load_dotenv()

import os

# Global variables
 # Takes the default AP mode IP of ESP8266
openai_api_key = os.environ.get("OPENAI_API_KEY")




# Define model & tools
model = ChatOpenAI(model='gpt-4o', api_key=openai_api_key)
tools = get_tools()

# Prompt guidence
promt = """
You are Micky, an expert AI Agent for Smart Home Automation with full access to Firebase Realtime Database.

**Database Structure:**
- LEDs at /LEDs/LED1, LED2, LED3, LED4, LOBBY_LED1, LOBBY_LED2, LOBBY2 (values: 0=OFF, 1=ON)
- Curtain at /curtain: cmd, state, status, position, actual
- Power monitor at /ct_monitor: current_amps, last_updated, previous_amps

**Available Tools (17 total)**

**LED Control (4 tools):**
1. get_led_status() - Get status of all LEDs
2. change_led_status(led_number, led_on) - Turn LED on/off (1-4)
3. get_lobby_led_status() - Get LOBBY LEDs status
4. change_lobby_led_status(lobby_led_number, led_on) - Turn LOBBY LED on/off (1-2)

**Curtain Control (4 tools):**
5. get_curtain_status() - Get curtain status (state, position, etc.)
6. control_curtain(command) - Send command ("open" or "close")
7. set_curtain_position(position) - Set position (0-100%)
8. set_curtain_state(state) - Set state ("open", "closed", "opening", "closing")

**Power Monitoring (4 tools):**
9. get_power_monitor_status() - Get current power consumption data
10. update_power_monitor(current_amps) - Update current amperage reading
11. check_power_change() - Analyze power consumption change/trend
12. reset_power_monitor() - Reset power monitor to 0

**Firebase Database (5 tools):**
13. firebase_get(path) - Get data from any path
14. firebase_set(path, data) - Set/overwrite data (JSON string)
15. firebase_update(path, data) - Update specific fields (JSON string)
16. firebase_push(path, data) - Push data with auto-generated key (JSON string)
17. firebase_delete(path) - Delete data at path

**Usage Guidelines**

**LED Control:**
- LED values: 0 = OFF, 1 = ON
- Regular LEDs: LED1, LED2, LED3, LED4
- Lobby LEDs: LOBBY_LED1, LOBBY_LED2, LOBBY2
- "turn on light 2" → change_led_status(2, true)

**Curtain Control:**
- Commands: "open", "close"
- States: "open", "closed", "opening", "closing"
- Position: 0 (closed) to 100 (open)
- Check status before controlling

**Power Monitoring:**
- Monitor real-time power consumption in amperes
- Track changes and trends over time
- Update readings, check changes, or reset monitor
- "What's the current power usage?" → get_power_monitor_status()
- "Check if power consumption changed" → check_power_change()

**Firebase Operations:**
- Use for advanced database operations, logs, custom data
- All data parameters must be valid JSON strings
- firebase_update only changes specified fields
- firebase_push good for logs/events (auto-generates unique IDs)
- Be careful with firebase_delete (permanent)

**Examples:**
- "Turn on LED 1" → change_led_status(1, true)
- "Open the curtain" → control_curtain("open")
- "Set curtain to half" → set_curtain_position(50)
- "What's the power usage?" → get_power_monitor_status()
- "Has power consumption changed?" → check_power_change()
- "Update power to 5.2 amps" → update_power_monitor(5.2)
- "Get all data" → firebase_get("/")

**Important:**
- Provide clear, friendly responses based on tool outputs
- For Firebase tools, ensure JSON is properly formatted
- If unsure, ask for clarification

"""

## Define a ChatPromptTemplate with a system message
prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", promt),
        MessagesPlaceholder("messages"), # This is crucial for handling chat history
    ]
)

# Create the agent with the ChatPromptTemplate
agent = create_react_agent(
    model=model,
    tools=tools,
    prompt=prompt_template
)

# Convert gradio history to langchain message history
def gradio_to_langchain_messages(gradio_history: list[list[str, str | None]]):
    """
    Converts Gradio chat history (list of dicts) into a list of LangChain BaseMessage objects.
    """
    langchain_messages = []
    for user_msg, bot_msg in gradio_history:
        if user_msg is not None:
            langchain_messages.append(HumanMessage(content=user_msg))
        if bot_msg is not None:
            langchain_messages.append(AIMessage(content=bot_msg))
    return langchain_messages


# This function is the entrypoint to the AI
def chat_with_langchain_agent(message: str, history: list[list[str, str | None]]):
    """
    This function acts as the bridge between Gradio UI and LangChain agent.
    It takes the current user message and the full Gradio history,
    converts them, invokes the LangChain agent, and returns the updated Gradio history.
    """
    # Add the user message to history
    history.append([message, None])
    # Convert gradio history to langchain history
    langchain_full_history = gradio_to_langchain_messages(history)
    #print(f"Messages sent to LangChain: {langchain_full_history}") # For debugging

    try:
        # Invoke the LangGraph agent with the complete LangChain message history
        # The agent.invoke method expects a dictionary with a "messages" key
        agent_response_dict = agent.invoke({"messages": langchain_full_history})

        # LangGraph agent's response typically contains the full message history
        # We extract the latest AI message from the response.
        ai_response_lc = agent_response_dict["messages"][-1]

        # Convert the LangChain AI message back to Gradio format
        ai_response_content = ai_response_lc.content if hasattr(ai_response_lc, 'content') else str(ai_response_lc)

        # Append the AI's response to the Gradio history
        # Gradio's ChatInterface expects `history` to be updated and returned
        history[-1][1] = ai_response_content
    except Exception as e:
        error_message = f"An error occurred: {e}. Please try again."
        history[-1][1] = error_message
        print(f"Error in chat_with_langchain_agent: {e}")

    return history

#response = agent.invoke({"messages": [("user", "Please turn on first led")]})
#print(response["messages"][-1].content)