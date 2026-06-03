from typing import List, Optional
from pydantic import BaseModel, Field, field_validator

class CaseInput(BaseModel):
    case_id: str = Field(..., description="Unique case identifier")
    transaction_amount: float = Field(..., gt=0, description="Amount involved in the flagged transaction")
    source_country: str = Field(..., min_length=2, max_length=3, description="ISO-3 letter code of country")
    destination_country: str = Field(..., min_length=2, max_length=3, description="ISO-3 letter code of destination")
    customer_risk_score: int = Field(..., ge=0, le=100, description="Pre-computed customer risk score")
    transaction_history_notes: Optional[str] = Field(None, description="Additional context on the transactions")

    @field_validator("source_country", "destination_country")
    @classmethod
    def validate_country_code(cls, v: str) -> str:
        if not v.isalpha():
            raise ValueError("Country code must contain only alphabetical letters")
        return v.upper()

class RiskSummaryOutput(BaseModel):
    risk_level: str = Field(..., description="Triaged risk level: LOW, MEDIUM, HIGH")
    reasoning: str = Field(..., description="Step-by-step reasoning supporting the assessment")
    matched_policies: List[str] = Field(default=[], description="List of internal policies verified")
    unsupported_claims: List[str] = Field(default=[], description="List of assumptions/claims not backed by facts")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in the assessment")

def check_citations(summary: str, retrieved_sources: List[str]) -> List[str]:
    """
    Validates if claims in the summary exist within the retrieved sources.
    Returns a list of unsupported claims (hallucinations or ungrounded statements).
    """
    unsupported = []
    # Basic keyword mapping/rule-based validation for starter template
    # Real systems use cross-encoders, NLI models, or LLM evaluation
    summary_lower = summary.lower()
    
    # If the summary mentions specific regulations (e.g. BSA, AMLD5) but sources don't contain them
    regulations = ["bsa", "amld5", "patriot act", "kyc"]
    for reg in regulations:
        if reg in summary_lower:
            matched = any(reg in src.lower() for src in retrieved_sources)
            if not matched:
                unsupported.append(f"Summary references regulatory act '{reg.upper()}' which is not in the policy evidence.")
                
    return unsupported
