from abc import ABC, abstractmethod
from typing import Dict, Any
import anthropic
from config.settings import ANTHROPIC_API_KEY

class BaseAgent(ABC):
    """Base class for all agents"""

    def __init__(self, agent_type: str, system_prompt: str, model: str = "claude-sonnet-4.5"):
        self.agent_type = agent_type
        self.system_prompt = system_prompt
        self.model = model
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    @abstractmethod
    def build_user_message(self, state: Dict[str, Any]) -> str:
        """Build user message from state (agent-specific)"""
        pass

    @abstractmethod
    def parse_response(self, response: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Parse LLM response and update state"""
        pass

    def invoke(self, state: Dict[str, Any], temperature: float = 1.0) -> Dict[str, Any]:
        """Call Claude API and parse response"""
        user_message = self.build_user_message(state)

        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            temperature=temperature,
            system=self.system_prompt,
            messages=[{"role": "user", "content": user_message}]
        )

        response_text = response.content[0].text
        return self.parse_response(response_text, state)
