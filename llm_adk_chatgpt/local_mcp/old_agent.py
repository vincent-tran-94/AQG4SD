import datetime
from google.adk.models.lite_llm import LiteLlm
from zoneinfo import ZoneInfo
from google.adk.agents import Agent
from dotenv import load_dotenv
import os

load_dotenv()
OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
MODEL_GPT_4O = "openai/gpt-4o"


"""
Documentations trouvés:
https://google.github.io/adk-docs/get-started/quickstart/#__init__py  Lancement d'un premier Agent IA sur la météo
https://docs.litellm.ai/docs/tutorials/google_adk#overview Exemple d'utilisation d'un modèle LLM externe en lien avec ADK 
(Cas ici avec ChatGPT)
"""

def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city for which to retrieve the weather report.

    Returns:
        dict: status and result or error msg.
    """
    if city.lower() == "new york":
        return {
            "status": "success",
            "report": (
                "The weather in New York is sunny with a temperature of 25 degrees"
                " Celsius (77 degrees Fahrenheit)."
            ),
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather information for '{city}' is not available.",
        }


def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city.

    Args:
        city (str): The name of the city for which to retrieve the current time.

    Returns:
        dict: status and result or error msg.
    """

    if city.lower() == "new york":
        tz_identifier = "America/New_York"
    else:
        return {
            "status": "error",
            "error_message": (
                f"Sorry, I don't have timezone information for {city}."
            ),
        }

    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    report = (
        f'The current time in {city} is {now.strftime("%Y-%m-%d %H:%M:%S %Z%z")}'
    )
    return {"status": "success", "report": report}


root_agent = Agent(
    name="weather_time_agent",
    model=LiteLlm(model=MODEL_GPT_4O,api_key=OPENAI_API_KEY), # LiteLLM model string format
    description=(
        "Agent to answer questions about the time and weather in a city."
    ),
    instruction=(
        "You are a helpful agent who can answer user questions about the time and weather in a city."
    ),
    tools=[get_weather, get_current_time],
)

