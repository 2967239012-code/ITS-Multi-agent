import asyncio

from langchain.agents import create_agent

from backend.agent_backend.loader.load_agent_propmt import load_agent_propmt
from backend.agent_backend.tools.local.knowledge_base import query_knowledge, get_search_result
from backend.knowledge_backend.utils.llm import model1, mode2

teachnical_agent=create_agent(
    model=model1,
    system_prompt=load_agent_propmt("technical_agent"),
    tools=[query_knowledge,get_search_result]
)
