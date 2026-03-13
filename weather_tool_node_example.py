from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, MessagesState, START, END   

@tool
def get_weather(location: str):
    """Fetch the current weather for a specific location."""
    weather_data = {  
        "San Francisco": "It's 60 degrees and foggy.",  
        "New York": "It's 90 degrees and sunny.",  
        "London": "It's 70 degrees and cloudy."  
    }  
    return weather_data.get(location, "Weather information is unavailable for this location.")

tool_node = ToolNode([get_weather],handle_tool_errors= False)
model = ChatOllama(model="qwen2.5:0.5b-instruct").bind_tools([get_weather])

def call_llm(state: MessagesState):
    message = state['messages']
    response = model.invoke(message[-1].content)

    # If the LLM generates a tool call, handle it
    if response.tool_calls:
        tool_result = tool_node.invoke({
            "messages": [response]
        })


        tool_message = tool_result["messages"][-1].content
        response.content += f"\nTool Result: {tool_message}"

    return {"messages": [response]}

workflow = StateGraph(MessagesState) 
workflow.add_node("call_llm", call_llm)  
# Step 7: Define edges to control the flow (LLM -> End) 
workflow.add_edge(START, "call_llm")  
workflow.add_edge("call_llm", END)  
# Step 8: Compile the workflow  
app = workflow.compile()  


# Step 9: Function to interact with the agent continuously  
def interact_with_agent():
    while True:
        user_input = input("You:")
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
        input_message = {
            "messages": 
                [("human", user_input)]
        }
        
        for chunk in app.stream(input_message, stream_mode="values"):
            chunk["messages"][-1].pretty_print()

interact_with_agent()