import os
from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from aml_compliance_agent.guardrails import RiskSummaryOutput, check_citations

# Mock Policy database
POLICY_DATABASE = {
    "high_risk_countries": "Policy Ref #102: Any transactions involving countries with a customer risk score > 80 or high-risk jurisdictions (e.g., sanction lists) must be marked as HIGH risk and routed to Human Review.",
    "amount_thresholds": "Policy Ref #205: Transactions exceeding $10,000 require verification of destination accounts and source-of-wealth proof. If missing, flag as MEDIUM risk.",
    "general_kyc": "Policy Ref #301: KYC documents must be validated within 30 days of transaction. Account status must be active. Failure to meet this requires immediate alert escalation."
}

class ComplianceAgentsWorkflow:
    def __init__(self):
        # Gracefully handle missing Gemini API key for testing
        api_key = os.getenv("GEMINI_API_KEY", "MOCK_KEY")
        if api_key == "MOCK_KEY":
            self.llm = None
        else:
            self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=api_key)
            
        self.parser = JsonOutputParser(pydantic_object=RiskSummaryOutput)

    def retrieve_policies(self, source: str, destination: str, amount: float) -> List[str]:
        """Simple retrieval function matching query attributes to policy database."""
        matched = []
        if amount > 10000:
            matched.append(POLICY_DATABASE["amount_thresholds"])
        if source in ["IRN", "PRK", "SYR"] or destination in ["IRN", "PRK", "SYR"]:
            matched.append(POLICY_DATABASE["high_risk_countries"])
        # Fallback to KYC general
        matched.append(POLICY_DATABASE["general_kyc"])
        return matched

    def analyze_case(self, case_data: Dict[str, Any]) -> Dict[str, Any]:
        retrieved_policies = self.retrieve_policies(
            case_data.get("source_country"),
            case_data.get("destination_country"),
            case_data.get("transaction_amount")
        )

        policies_text = "\n".join(retrieved_policies)

        # Prompt contract
        prompt_tmpl = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert AML Compliance Triage Agent.\n"
                "Analyze the case details against the retrieved policies.\n"
                "Retrieved Policies:\n{policies}\n\n"
                "Instructions:\n"
                "- Assess the correct risk level: LOW, MEDIUM, or HIGH.\n"
                "- Provide clear, facts-only reasoning.\n"
                "- Highlight if any claims are unsupported or require human verification.\n"
                "- Formulate your output strictly in JSON.\n"
                "{format_instructions}"
            )),
            ("user", (
                "Case Details:\n"
                "- Case ID: {case_id}\n"
                "- Amount: ${amount}\n"
                "- Source Country: {source}\n"
                "- Destination Country: {destination}\n"
                "- Customer Risk Score: {risk_score}\n"
                "- Transaction Notes: {notes}"
            ))
        ])

        # If LLM is not initialized (e.g. mock run), return structured mock response
        if not self.llm:
            risk = "LOW"
            reason = "Mock analysis: transaction amount is moderate and country codes are standard."
            if case_data.get("transaction_amount", 0) > 10000:
                risk = "MEDIUM"
                reason = "Mock analysis: transaction amount is above $10,000 threshold, requiring KYC verification."
            if case_data.get("customer_risk_score", 0) > 80:
                risk = "HIGH"
                reason = "Mock analysis: customer risk score exceeds critical threshold of 80."

            unsupported = check_citations(reason, retrieved_policies)
            return {
                "risk_level": risk,
                "reasoning": reason,
                "matched_policies": retrieved_policies,
                "unsupported_claims": unsupported,
                "confidence_score": 0.9
            }

        # Run model chain
        chain = prompt_tmpl | self.llm | self.parser
        raw_result = chain.invoke({
            "policies": policies_text,
            "format_instructions": self.parser.get_format_instructions(),
            "case_id": case_data.get("case_id"),
            "amount": case_data.get("transaction_amount"),
            "source": case_data.get("source_country"),
            "destination": case_data.get("destination_country"),
            "risk_score": case_data.get("customer_risk_score"),
            "notes": case_data.get("transaction_history_notes", "")
        })

        # Apply output guardrail checks (Groundedness/Citation coverage)
        unsupported = check_citations(raw_result.get("reasoning", ""), retrieved_policies)
        raw_result["unsupported_claims"] = unsupported
        raw_result["matched_policies"] = retrieved_policies

        return raw_result
