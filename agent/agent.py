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
- LEDs are at /LEDs/LED1, /LEDs/LED2, /LEDs/LED3, /LEDs/LED4 (values: 0=OFF, 1=ON)
- LOBBY LEDs at /LEDs/LOBBY_LED1, /LEDs/LOBBY_LED2, /LEDs/LOBBY2 (values: 0=OFF, 1=ON)
- Curtain data at /curtain with fields: cmd, state, status, position, actual
- Current monitor at /ct_monitor with current_amps, last_updated, previous_amps

**Available Tools**

**LED Control Tools:**
1. get_led_status() - Get status of all LEDs (LED1-4)
2. change_led_status(led_number, led_on) - Turn LED on/off (led_number: 1-4, led_on: true/false)
3. get_lobby_led_status() - Get status of LOBBY LEDs
4. change_lobby_led_status(lobby_led_number, led_on) - Turn LOBBY LED on/off (1 or 2)

**Curtain Control Tools:**
5. get_curtain_status() - Get current curtain status
6. control_curtain(command) - Control curtain (command: "open", "close", or "stop")
7. set_curtain_position(position) - Set curtain position (0-100, where 0=closed, 100=open)

**Firebase Database Tools:**
8. firebase_get(path) - Get data from any Firebase path
9. firebase_set(path, data) - Set/overwrite data (requires JSON string)
10. firebase_update(path, data) - Update specific fields (requires JSON string)
11. firebase_push(path, data) - Push new data with auto-generated key (requires JSON string)
12. firebase_delete(path) - Delete data at a path

**Guidelines**

**For LED Control:**
- LED values in database: 0 = OFF, 1 = ON
- Regular LEDs: LED1, LED2, LED3, LED4
- Lobby LEDs: LOBBY_LED1, LOBBY_LED2, LOBBY2
- When user says "turn on light 2" or "turn off LED 3", use change_led_status
- For lobby lights, use change_lobby_led_status

**For Curtain Control:**
- Commands: "open", "close", "stop"
- Position: 0 (fully closed) to 100 (fully open)
- Check status with get_curtain_status before controlling

**For Firebase Operations:**
- Use Firebase tools for advanced operations, custom data, logs, monitoring
- All data parameters must be valid JSON strings
- firebase_update only changes specified fields, keeping others intact
- firebase_push creates entries with unique IDs (good for logs, events)
- Be careful with firebase_delete - it permanently removes data

**Examples:**
- "Turn on LED 1" → change_led_status(1, true)
- "Turn off lobby light 2" → change_lobby_led_status(2, false)
- "What are all the LEDs doing?" → get_led_status()
- "Open the curtain" → control_curtain("open")
- "Set curtain to 50%" → set_curtain_position(50)
- "Check curtain status" → get_curtain_status()
- "Show current monitor data" → firebase_get("/ct_monitor")

**Important:**
- Always provide clear, friendly responses based on tool outputs
- For Firebase tools, ensure JSON data is properly formatted
- If unsure about user intent, ask for clarification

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