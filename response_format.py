
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

class ContactInfo(BaseModel):
    """Contact information for a person."""
    name: str = Field(description="The name of the person")
    email: str = Field(description="The email address of the person")
    phone: str = Field(description="The phone number of the person")

llm = ChatOllama(model="qwen2.5:7b-instruct").with_structured_output(ContactInfo)

agent = create_agent(
    model=llm,
    response_format=ContactInfo  # Auto-selects ProviderStrategy
)

input_message = {
    "messages":
    [{"role": "user", "content": "Extract contact info from: John Doe, john@example.com, (555) 123-4567"}]
}

# for chunk in agent.stream(input=input_message,stream_mode="values"):
#     chunk['messages'][-1].pretty_print()


prompt = ChatPromptTemplate.from_messages([
    ("user","{message}")
])

runner = prompt | llm

# result = runner.invoke({
#     "message": "Extract contact info from: John Doe, john@example.com, (555) 123-4567"
# })

input_message = {
    "message": "Extract contact info from: John Doe, john@example.com, (555) 123-4567"
}
for chunk in runner.stream(input=input_message,stream_mode="values"):
    print(chunk)