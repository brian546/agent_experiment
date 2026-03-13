# Build langgraph state graph
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END


from langchain_core.runnables.graph import MermaidDrawMethod
import random
import os

# Define the state structure
class HelloWordState(TypedDict):
    greeting: str
    
# Define the node function
def hello_world_node(state: HelloWordState):
    state["greeting"] = "Hello World, " + state["greeting"]

    return state

def exclamation_node(state:HelloWordState):
    state["greeting"] += "!!!"
    return state

# Initialize the graph and add the node
builder = StateGraph(HelloWordState)
builder.add_node('greet', hello_world_node)
builder.add_node('exclamation',exclamation_node)
# Define the flow of execution using edges
builder.add_edge(START, 'greet')
builder.add_edge('greet','exclamation')
builder.add_edge('greet', END)

# Compile and run the graph
graph = builder.compile()
result = graph.invoke({'greeting': 'from LangGraph!'})
print(result)

# Draw the graph using Mermaid
mermaid_png = graph.get_graph(xray=1).draw_mermaid_png(draw_method=MermaidDrawMethod.API)

OUTPUT_FOLDER = "."
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
filename = os.path.join(OUTPUT_FOLDER, f"lesson1_graph_{random.randint(1000,9999)}.png")

with open(filename,"wb") as f:
    f.write(mermaid_png)
