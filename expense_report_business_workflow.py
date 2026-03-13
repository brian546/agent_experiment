import asyncio
from langchain_core.tools import tool
import operator
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from pydantic import BaseModel, Field
from typing import Annotated, List, Tuple, Union, Optional
from langchain_core.prompts import ChatPromptTemplate
from langgraph.checkpoint.memory import MemorySaver

# Enchanced tools with error handling and input validation 
@tool
def validate_expense_report(report_id: str) -> str:
    """Validates an employees's expense report
    """
    if not report_id or not isinstance(report_id,str):
        return "Error: Invalid report ID provided"
    try:
        return f"Expense report {report_id} is valid."
    except Exception as e:
        return f"Error validating expoense report: {str(e)}"
    
@tool
def check_policy_compliance(report_id: str) -> str:
    """Checks whether the report compiles with company policy"""
    if not report_id or not isinstance(report_id,str):
        return "Error: Invalid report ID provided"
    
    try: 
        return f"Report {report_id} complies with company policy."
    
    except Exception as e:
        return f"Error checking policy compliance: str{e}"

@tool
def route_to_manager(re)
    
    