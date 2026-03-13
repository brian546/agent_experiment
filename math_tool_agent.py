from langchain_core.tools import tool

from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition

llm = ChatOllama(model="qwen2.5:7b-instruct")

@tool
def multiply(a: int, b: int) -> int:
    """
    Multiplies two numbers 
    """
    return a*b

@tool
def add(a: int, b: int) -> int:
    """
    Sum up two numbers
    """
    return a+b


# tell llm the available tools
llm_with_tools = llm.bind_tools([multiply, add])

def tool_calling_llm(state: MessagesState):
    """
    Node that calls the LLM with tools bound
    """
    return {"messages": [
        llm_with_tools.invoke(state["messages"])
    ]}

builder = StateGraph(MessagesState) 
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools",ToolNode([multiply, add]))

builder.add_edge(START,"tool_calling_llm")

# tools_condition return "tools" if tool_calls is not empty else "__end__"
builder.add_conditional_edges(
    "tool_calling_llm",
    tools_condition
)
builder.add_edge("tools","tool_calling_llm")

graph = builder.compile()

def simulate():
    user_input = {"messages":[
        ("user","can you add 7 by 8 first, and then mutiply by 15")
    ]}

    for chunk in graph.stream(user_input,stream_mode="values"):
        print(chunk['messages'][-1])
        # chunk['messages'][-1].pretty_print()
 

simulate() 