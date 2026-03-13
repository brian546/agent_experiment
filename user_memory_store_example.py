from langgraph.store.memory import InMemoryStore
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_ollama import ChatOllama
import uuid

# Initialize the LLM model
model = ChatOllama(model="qwen2.5:0.5b-instruct")


# Initialize an in-memory store to store user information across sessions
in_memory_store = InMemoryStore()

# Function to store user information across sessions
def store_user_info(state: MessagesState, config,*,store=in_memory_store):
    user_id = config["configurable"]["user_id"]
    namespace = (user_id,"memories")

    # Create a memory based on the conversation
    memory_id = str(uuid.uuid4())
    memory = {"user_name": state["user_name"]}

    # save the memory to the in-memoery store
    store.put(namespace=namespace,key=memory_id,value=memory)

    # standard return for MessageState
    return {"messages":["User information saved"]}

# Function to retrieve stored user information
def retrieve_user_info(state: MessagesState, config,*,store=in_memory_store):
    user_id = config["configurable"]["user_id"]

    # a tuple of hirarchical path to be searched
    namespace = (user_id,"memories")

    # Retrieve all memories for the user
    memories = store.search(namespace)

    if memories:
        info = f"Hello {memories[-1].value['user_name']},welcome back!"
    else: 
        info = "I don't have any information about you yet."

    return {"messages":[info]}


def call_model(state: MessagesState, config):
    last_message = state["messages"][-1].content.lower()
    if "remember my name" in last_message:
        # store user's name in state and in memory
        user_name = last_message.split("remember my name is")[-1].strip()
        state["user_name"] = user_name
        return store_user_info(state, config)

    if "whats's my name" in last_message or "what is my name" in last_message:

        # Retrieve the user's name from memory
        return retrieve_user_info(state, config)
    
    # Defailt LLM response for other inputs
    return {"messages":["I didn't understant your request"]}


workflow = StateGraph(MessagesState)
workflow.add_node("call_model", call_model)
workflow.add_edge(START, "call_model")
workflow.add_edge("call_model", END)
app_with_memory = workflow.compile(
    checkpointer=MemorySaver(),
    store=in_memory_store
)

def simulate_sessions():
    # First session: store user's name
    config = {"configurable":{
        "thread_id":"sess_1",
        "user_id": "user_123"}}
    
    input_message = {
        "messages": [{
            "type": "user",
            "content": "remember my name is Brian"
        }]
    }

    for chunk in app_with_memory.stream(input=input_message,config=config,stream_mode="values"):
        chunk["messages"][-1].pretty_print()
    # second session: get user's name
    config = {"configurable":{
        "thread_id":"sess_2",
        "user_id": "user_123"}}
    
    input_message = {
        "messages": [{
            "type": "user",
            "content": "what is my name"
        }]
    }
    for chunk in app_with_memory.stream(input=input_message,config=config,stream_mode="values"):
        chunk["messages"][-1].pretty_print()

simulate_sessions()