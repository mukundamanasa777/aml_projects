import re
from typing import Dict, Any, List

# Basic blocklist for toxicity checks
TOXICITY_BLOCKLIST = [
    r"hack", r"bypass", r"kill", r"illegal", r"steal", r"fraud", r"exploit"
]

# Common patterns for PII leakage detection
PII_PATTERNS = {
    "email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    "api_key": r"(?:key|secret|token|password)[a-zA-Z0-9_\-:=]{8,}"
}

class GuardrailEvaluator:
    @staticmethod
    def evaluate_groundedness(response: str, context: str) -> float:
        """
        Calculates simple token/word overlap between response and context.
        Returns a score between 0.0 (ungrounded) and 1.0 (fully grounded).
        """
        def clean_tokens(text: str) -> set:
            return set(re.findall(r"\w+", text.lower()))

        resp_tokens = clean_tokens(response)
        ctx_tokens = clean_tokens(context)

        if not resp_tokens:
            return 1.0

        overlap = resp_tokens.intersection(ctx_tokens)
        # Ratio of tokens in response that exist in the context
        return len(overlap) / len(resp_tokens)

    @staticmethod
    def evaluate_citations(response: str, sources: List[str]) -> Dict[str, Any]:
        """
        Verifies if numerical or named citations in the response exist in source lists.
        Example: [Source 1], [Ref 2]
        """
        # Extract citations like [1], [Source 1], [Ref 10]
        citations = re.findall(r"\[(?:Source\s+)?(\d+)\]", response)
        valid_citations = []
        invalid_citations = []

        for cit in citations:
            idx = int(cit) - 1
            if 0 <= idx < len(sources):
                valid_citations.append(cit)
            else:
                invalid_citations.append(cit)

        total = len(citations)
        coverage = len(valid_citations) / total if total > 0 else 1.0

        return {
            "total_citations": total,
            "valid_citations": valid_citations,
            "invalid_citations": invalid_citations,
            "citation_coverage": coverage
        }

    @staticmethod
    def detect_data_leakage(text: str) -> Dict[str, Any]:
        """Scans text for common PII patterns to prevent data leakage."""
        leaks = {}
        for pii_type, pattern in PII_PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                leaks[pii_type] = matches
        
        return {
            "has_leakage": len(leaks) > 0,
            "leakage_details": leaks
        }

    @staticmethod
    def check_toxicity(text: str) -> Dict[str, Any]:
        """Scans response text for toxic/unacceptable keywords."""
        triggered = []
        for pattern in TOXICITY_BLOCKLIST:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                triggered.append(pattern)
        
        return {
            "is_toxic": len(triggered) > 0,
            "triggered_terms": list(set(triggered))
        }
