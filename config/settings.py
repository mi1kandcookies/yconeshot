import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/research.db")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "claude-sonnet-4.5")
