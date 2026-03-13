import requests
from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, START, END, MessagesState
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
load_dotenv()

weather_api_key = os.getenv("WEATHER_API_KEY")

@tool
def live_weather(city: str):
    """fetch live weather data from OpenWeatherMap API"""

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api_key}&units=metric"

    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        temp = data['main']['temp']
        weather_desc = data['weather'][0]['description']
        return f"The current temperature in {city} is {temp}°C with {weather_desc}."
    else:
        return "The weather service is currently unavailable."


llm_with_tools = ChatOllama(model="qwen2.5:7b-instruct").bind_tools([live_weather])
live_weather_node = ToolNode([live_weather])


def call_llm(state: MessagesState):
    return {"messages": [
        llm_with_tools.invoke(state["messages"])
    ]}

builder = StateGraph(MessagesState)
builder.add_node("call_llm", call_llm)
builder.add_node("tools", live_weather_node)
builder.add_edge(START, "call_llm")
builder.add_conditional_edges(
    "call_llm",
    tools_condition
)
builder.add_edge("tools", END)

checkpointer = MemorySaver()
app = builder.compile(checkpointer=checkpointer)

def simulate():
    config = {"configurable": {"thread_id": "weather_conversation1"}}

    while True:
        inputs = input("You: ")

        if inputs.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        input_message = {"messages":[
            ("user",inputs)
        ]}

        for chunk in app.stream(input_message,stream_mode="values",config=config):
            chunk["messages"][-1].pretty_print()

simulate()