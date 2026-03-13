from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
# define tools
def product_info(product_name: str) -> str:
    """Fetch prodict information of iPhone 20."""

    prodict_catalog = {
        "iPhone 20": "The latest iPhone features an A15 chip and improved camera.",
        "MacBook": "The new MacBook has an M2 chip and a 14-inch Retina display.",
    }

    return prodict_catalog.get(product_name, "Product information is unavailable.")

checkpointer = MemorySaver()


# def add(a: int, b: int) -> int:
#     """Add two numbers."""
#     return a + b

# def multiply(a: int, b: int) -> int:
#     """Multiply two numbers."""
#     return a * b


tools = [product_info]

llm = ChatOllama(model="qwen2.5:7b-instruct")
agent = create_agent(llm, tools, checkpointer=checkpointer)

config = {"configurable": {"thread_id": "product_info_conversation1"}}


input1 = {
    "messages": [
        ("user","Hi, I'm James. Tell me about the new iPhone 20.")
    ]
}

messages = agent.invoke(input1,config=config)

for message in messages["messages"]:
    message.pretty_print()

input2 = {
    "messages": [
        ("user","Tell me more about the device.")
    ]
}
    
messages = agent.invoke(input2,config=config)

for message in messages["messages"]:
    message.pretty_print()