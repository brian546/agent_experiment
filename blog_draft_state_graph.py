import os
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_ollama import ChatOllama

llm = ChatOllama(model="qwen2.5:7b-instruct")

class State(TypedDict):
    input: str
    draft_content: str

def create_draft(state: State):  
    print("--- Generating Draft ---")
    # Prepare the prompt for generating the blog content  

    prompt = f"Write a blog post on the topic: {state['input']}"  

    # Call the LangChain ChatOpenAI instance to generate the draft  
    response = llm.invoke([{"role": "user", "content": prompt}])  

    # Extract the generated content  
    state["draft_content"] = response.content  
    print(f"Generated Draft:\n{state['draft_content']}")  
    
    return state

def review_draft(state: State):
    print("--- Reviewing Draft ---")
    print(f"Draft Content:\n{state['draft_content']}")  
 
    return state

def publish_content(state: State):
    print("--- Publishing Content ---")
    print(f"Publishing the following content:\n{state['draft_content']}")  
 
    return state

# Build the graph
builder = StateGraph(State)
builder.add_node("create_draft", create_draft)
builder.add_node("review_draft", review_draft)
builder.add_node("publish_content", publish_content)

# Define flow
builder.add_edge(START, "create_draft")
builder.add_edge("create_draft", "review_draft")
builder.add_edge("review_draft", "publish_content")
builder.add_edge("publish_content", END)

# Set up memory and breakpoints
memory = MemorySaver()
graph = builder.compile(
    checkpointer=memory,
    interrupt_before=["publish_content"] # parse the content and ask for user approval before publishing
)

config = {
    "configurable": {"thread_id": "state_graph_conversation1"}
}

initial_input = {
    "input": "The future of AI in healthcare"
}

for event in graph.stream(initial_input, stream_mode="values", config=config):
    print(event)

user_approval = input("Do you want to proceed to publish the content? (yes/no): ")

if user_approval.lower() == "yes":
    for event in graph.stream(None, stream_mode="values", config=config):
        print(event)

else:
    print("Execution halted by user.")

