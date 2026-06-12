import aiomysql
from langchain.agents import create_agent
from langgraph.checkpoint.mysql.aio import AIOMySQLSaver
from backend.agent_backend.loader.load_agent_propmt import load_agent_propmt
from backend.agent_backend.tools.local.agent_factory import teachical_expert, service_export
from backend.knowledge_backend.utils.llm import  mode2

mainAgent = create_agent(
    model=mode2,
    system_prompt=load_agent_propmt("orchestrator_v1"),
    tools=[teachical_expert, service_export],
)



