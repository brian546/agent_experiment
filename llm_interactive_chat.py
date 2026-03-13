from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, MessagesState, START, END

# Initialize the LLM model
model = ChatOllama(model="qwen2.5:0.5b-instruct")

def call_llm(state: MessagesState):
    message = state['messages']
    response = model.invoke(message[-1].content)
    return {"messages": [response]}

builder = StateGraph(MessagesState)

builder.add_node('call_llm', call_llm)

builder.add_edge(START, 'call_llm')
builder.add_edge('call_llm', END)

graph = builder.compile()

input_message = {
    "messages": [
        {"role": "user", "content": "What is the capital of Kenya?"}
    ]
}

"""
Want token-by-token streaming (like ChatGPT)?
→ Use stream_mode="messages" or astream_events(…, version="v2")
Building UI and only want to append new content efficiently?
→ Try stream_mode="updates"
Debugging strange loops / infinite runs?
→ stream_mode="debug"
Need both full state + tokens?
→ stream_mode=["values", "messages"]
"""

def interact_with_agent():
    while True:
        user_input = input("You:")
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
        input_message = {
            "messages": [
                {"role": "user", "content": user_input}
            ]
        }
        
        for chunk in graph.stream(input_message, stream_mode="values"):
            chunk["messages"][-1].pretty_print()

interact_with_agent()