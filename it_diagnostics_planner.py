from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class GreetingState(TypedDict):
    greeting: str

def normalize_greeting_node(state: GreetingState):
    state['greeting'] = state['greeting'].lower()
    return state

def hi_greeting_node(state: GreetingState):
    state['greeting'] = "Hi there," + state['greeting']
    return state

def regular_greeting_node(state: GreetingState):
    state['greeting'] = "Hello," + state['greeting']
    return state

def choose_greeting_node(state: GreetingState):
    if "hi" in state['greeting']:
        return "hi_greeting"
    else:
        return "regular_greeting"
    

builder = StateGraph(GreetingState)
builder.add_node('normalize_greeting', normalize_greeting_node)
builder.add_node('hi_greeting', hi_greeting_node)
builder.add_node('regular_greeting', regular_greeting_node)

builder.add_edge(START, 'normalize_greeting')
builder.add_conditional_edges('normalize_greeting', choose_greeting_node, ["hi_greeting","regular_greeting"])
builder.add_edge('hi_greeting', END)
builder.add_edge('regular_greeting', END)

graph = builder.compile()
result = graph.invoke({'greeting': 'how are you?'})
print(result)