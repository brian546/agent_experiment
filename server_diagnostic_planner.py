import operator  
import os 
from langgraph.graph import StateGraph, START, END  
from langchain_ollama import ChatOllama  
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain.tools import tool
from typing import List, Annotated, Tuple, Union
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

@tool
def check_cpu_usage():
    """Simulate checking the CPU usage."""

    return "CPU Usage is 85%."

@tool
def check_disk_space():
    """
    Simulate checking the disk space.
    """

    return "Disk space is 10% free."

@tool
def check_netwrok():
    """
    Simulate checking network connectivity
    """

    return "Network connectivity is stable."

@tool
def restart_server():
    """
    Simulates restarting the server
    """

    return "Server restarted successfully."

tools = [check_cpu_usage,check_disk_space,check_netwrok,restart_server]

# prompt = ChatPromptTemplate.from_messages([
#     ("system","You are an IT diagnostics")
# ])
# prompt.pretty_print()

llm = ChatOllama(model="qwen2.5:7b-instruct")
agent_exceutor = create_agent(llm,tools,system_prompt="You are an IT diagnostics")
# create_react_agent()

class PlanExecute(TypedDict):
    input: str
    plan: List[str]
    past_steps: Annotated[List[Tuple],operator.add] # update by appending
    response: str

class Plan(BaseModel):
    steps: List[str]

class Response(BaseModel):
    response: str


class Act(BaseModel):
    action: Response | Plan = Field(description="Action to perform. If you want to respond to user, use Response.""If you need to further use tools to get the answer, use Plan")

planner_prompt = ChatPromptTemplate.from_messages([
    ("system","""For the given server issue, create a step-by-step diagnostic plan including CPU, disk, and network checks, followed by a server restart if neccessary. One short sentence for one step"""),
    ("placeholder","{message}")
])

planner = planner_prompt | ChatOllama(model="qwen2.5:7b-instruct", temperature=0).with_structured_output(Plan)


replanner_prompt = ChatPromptTemplate.from_template(
    """
    For the given task, update the plan based on the current results:
    Your original task was: 
    {input}
    Your have completed the following steps:
    {past_steps}
    Update the plan accordingly. Only include the remaining tasks. If the server needs to be restarted, include that in the plan
    """)

replanner = replanner_prompt | ChatOllama(model="qwen2.5:7b-instruct", temperature=0).with_structured_output(Act)

#Execution step funciton
async def execute_step(state: PlanExecute):
    plan = state["plan"]
    task = plan[0]
    task_formmated = f"Executing plan: {task}."
    agent_response = await agent_exceutor.ainvoke(
        {"messages":[
            ("user",task_formmated)
        ]}
    )

    return {"past_steps": [(
        task,agent_response['messages'][-1].content
    )]}

# Planning step function
async def plan_step(state: PlanExecute):
    plan = await planner.ainvoke({
        "messages": [("user",state["input"])]
    })
    return {"plan": plan.steps}

# Re-planning step function
async def replan_step(state: PlanExecute):
    output = await replanner.ainvoke(state)
    # if the replanner decides to return a response, we use it as the final answer
    if isinstance(output.action, Response):
        return {"response": output.action.response}
    
    else:
        return {"plan": output.action.steps}
    
def should_end(state: PlanExecute):

    if "response" in state and state["response"]:
        return END
    else: 
        return "agent"
    
workflow = StateGraph(PlanExecute)
workflow.add_node("planner",plan_step)
workflow.add_node("agent",execute_step)
workflow.add_node("replan",replan_step)

workflow.add_edge(START, "planner")
workflow.add_edge("planner","agent")
workflow.add_edge("agent","replan")
workflow.add_conditional_edges("replan",should_end,["agent",END])

app = workflow.compile()

 
app.get_graph(xray=True).draw_mermaid_png(output_file_path='graph.png')

# run agent
config = {"recursion_limit": 50}

import asyncio
async def run_plan_and_execute():
    inputs = {
        "input": "Diagnose the server issue and restart if necessary"
    }

    async for event in app.astream(inputs,config=config):
        print(event)

asyncio.run(run_plan_and_execute())