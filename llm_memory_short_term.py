from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_ollama import ChatOllama


model = ChatOllama(model="qwen2.5:0.5b-instruct")

# Update node function to invoke all messages to give the LLM context

def call_llm(state: MessagesState):
    messages = state["messages"]
    response = model.invoke(messages)
    return {"messages": [response]}

# Initialize the checkointer for short-term memory
checkpointer = MemorySaver()

# Defile the graph
workflow = StateGraph(MessagesState)

workflow.add_node("call_llm", call_llm)

workflow.add_edge(START, "call_llm")
workflow.add_edge("call_llm", END)

# Compile the workflow with short-term memory
app_with_memory = workflow.compile(checkpointer=checkpointer)

def interact_with_agent_with_memory():
    thread_id = "conversation_1"  # Unique identifier for the conversation

    # Invoke the graph with short-memoery enabled
    # a config needs to include key "configurable" and associated dict with key "thread_id"
    config = {"configurable": {"thread_id": thread_id}}

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
        input_message = {
            "messages": [("human", user_input)]
        }



        for chunk in app_with_memory.stream(input_message, stream_mode="values", config=config):
            chunk["messages"][-1].pretty_print()


        # return MessageState object
        print(app_with_memory.get_state(config).values)

    # thread_id = "conversation_2"
    # # Invoke the graph with short-memoery enabled
    # config = {"configurable": {"thread_id": thread_id}}

    # while True:
    #     user_input = input("You: ")
    #     if user_input.lower() in ["exit", "quit"]:
    #         print("Goodbye!")
    #         break
    #     input_message = {
    #         "messages": [("human", user_input)]
    #     }



    #     for chunk in app_with_memory.stream(input_message, stream_mode="values", config=config):
    #         chunk["messages"][-1].pretty_print()
            
interact_with_agent_with_memory()