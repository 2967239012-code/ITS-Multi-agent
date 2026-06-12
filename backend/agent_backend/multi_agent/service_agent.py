import asyncio

from langchain.agents import create_agent

from backend.agent_backend.loader.load_agent_propmt import load_agent_propmt
from backend.agent_backend.tools.local.map_agent_tool import get_location_text, search_longitude_servation, get_bdmap, \
    get_destination_location, get_around, navigation_route_between_current_place_and_destination
from backend.knowledge_backend.utils.llm import model1, mode2

service_agent=create_agent(
    model=model1,
    system_prompt=load_agent_propmt("comprehensive_service_agent"),
    tools=[get_location_text,search_longitude_servation,get_bdmap,get_destination_location,get_around,
           navigation_route_between_current_place_and_destination]
)
