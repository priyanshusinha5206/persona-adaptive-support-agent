"""
Configuration and environment loading for the Persona-Adaptive Support Agent.
"""
import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK: bool = os.getenv("USE_MOCK", "false").lower() in ("true", "1", "yes")

# Critic threshold — if any score is below this, response is regenerated once
CRITIC_THRESHOLD: int = int(os.getenv("CRITIC_THRESHOLD", "7"))

# Knowledge base path
KB_PATH: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "kb", "knowledge_base.json")
