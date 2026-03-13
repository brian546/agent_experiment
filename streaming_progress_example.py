from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.types import StreamWriter
from time import sleep  

def long_running_node(state: MessagesState, writer: StreamWriter):
    for i in range(1,6):
        sleep(1)
        writer({"progress": f"Processing step {i}/5"})

    return {"messages": ["Task completed!"]}

workflow = StateGraph(MessagesState)
workflow.add_node("long_running_node", long_running_node)
workflow.add_edge(START, "long_running_node")
workflow.add_edge("long_running_node", END) 

app = workflow.compile()

def simulate_interaction():
    input_message = {"messages": [("user", "Start the long running task")]}

    for result in app.stream(input_message, stream_mode=["custom","updates"]):
        print(result)

simulate_interaction()