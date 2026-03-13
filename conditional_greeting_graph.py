from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel

class UserState(BaseModel):
    message: str
    is_premium: bool

def greet_user(state:UserState):
    state['message'] = "Welcome!"
    return state

def premium_greeting(state:UserState):
    state['message'] += " Thank you for being a premium user!"
    return state

def regular_greeting(state:UserState):
    state['message'] += " Enjoy our services!"
    return state

def check_subscription(state: UserState):
    if state["is_premium"]:
        return "premium_greeting"
    else: 
        return "regular_greeting"

graph_builder = StateGraph(UserState)
graph_builder.add_node('greet_user', greet_user)
graph_builder.add_node("check_subscription", check_subscription)
graph_builder.add_node('premium_greeting', premium_greeting)
graph_builder.add_node('regular_greeting', regular_greeting)

graph_builder.add_edge(START, 'greet_user')
graph_builder.add_conditional_edges('greet_user', check_subscription)
graph_builder.add_edge('premium_greeting', END)
graph_builder.add_edge('regular_greeting', END)

graph = graph_builder.compile()
print('='*80)
print("Premium User")
print('='*80)
result = graph.invoke({'message': '', 'is_premium': True})
print(result)

print('='*80)
print("Regular User")
print('='*80)
result = graph.invoke({'message': '', 'is_premium': False})

print(result)