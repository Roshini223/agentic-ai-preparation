import os
import sys
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

class AgentConfig(BaseModel):
    environment: str
    api_key_loaded: bool

config = AgentConfig(
    environment=os.getenv("ENVIRONMENT", "unknown"),
    api_key_loaded=bool(os.getenv("OPENAI_API_KEY"))
)

print("Python Path:", sys.executable)
print("Config Verified:", config.model_dump())