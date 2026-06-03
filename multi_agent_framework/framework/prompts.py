from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

class PromptContract(BaseModel):
    """
    Standard schema to version, construct, and validate prompts
    across multiple LLM providers (Gemini, OpenAI, Vertex AI).
    """
    system_instruction: str = Field(..., description="System context or instructions")
    user_template: str = Field(..., description="User prompt template with placeholder tokens")
    version: str = Field("1.0.0", description="Semantic version of prompt contract")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata tags (e.g. region, department)")

    def format_user_prompt(self, variables: Dict[str, Any]) -> str:
        """Formats user_template with variables, raising error if keys are missing."""
        try:
            return self.user_template.format(**variables)
        except KeyError as e:
            raise ValueError(f"Missing required key '{e.args[0]}' in prompt variables.")

# Example contract definition
TriagerPromptContract = PromptContract(
    system_instruction="You are a compliance assistant triaging incoming customer complaints.",
    user_template="Review this message: '{message}' and assess priority (LOW, MEDIUM, HIGH).",
    version="1.0.1",
    metadata={"service": "aml_triage", "owner": "risk_team"}
)
