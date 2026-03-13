from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

class State(TypedDict):
    input: str

def step_1(state: State):
    print("--Step 1--")
    return state

def step_2(state: State):
    print("--Step 2--")
    return state

# Build the graph
builder = StateGraph(State)
builder.add_node("step_1", step_1)
builder.add_node("step_2", step_2)

# Define flow
builder.add_edge(START, "step_1")
builder.add_edge("step_1", "step_2")
builder.add_edge("step_2", END)

# Set up memory and breakpoints
memory = MemorySaver()

graph = builder.compile(
    checkpointer=memory,
    # interrupt_before=["step_2"] 
)

config = {
    "configurable": {"thread_id": "state_graph_conversation1"}
}

initial_input = {
    "input": "Hello, LangGraph!"
}

for event in graph.stream(initial_input, stream_mode="values", config=config):
    print(event)

user_approval = input("Do you want to proceed to step 2? (yes/no): ")

next_input = {
    "input": "Hello again , LangGraph!"
}
if user_approval.lower() == "yes":
    for event in graph.stream(next_input, stream_mode="values", config=config):
        print(event)
else:
    print("Execution halted by user.")