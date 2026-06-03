import time
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from aml_compliance_agent.database import init_db, get_db, CaseAudit, ReviewerFeedback
from aml_compliance_agent.guardrails import CaseInput
from aml_compliance_agent.agents import ComplianceAgentsWorkflow

app = FastAPI(
    title="AML Compliance Triage & Evidence Summaries Agent",
    description="FastAPI service for compliance case routing, evidence summaries, and guardrail validation.",
    version="1.0.0"
)

# Initialize Database tables
@app.on_event("startup")
def startup_event():
    init_db()

workflow = ComplianceAgentsWorkflow()

@app.post("/triage", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def triage_case(case_in: CaseInput, db: Session = Depends(get_db)):
    """
    Accepts transaction data, runs multi-agent compliance validation,
    applies input/output guardrails, and stores records in SQL.
    """
    # Check if case was already processed
    existing = db.query(CaseAudit).filter(CaseAudit.case_id == case_in.case_id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Case ID {case_in.case_id} has already been triaged.")

    start_time = time.time()
    
    try:
        # Run agent analysis workflow
        analysis = workflow.analyze_case(case_in.dict())
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent workflow execution failed: {str(e)}"
        )

    latency_ms = int((time.time() - start_time) * 1000)

    # Determine final routing status
    # If high risk or contains unsupported claims, route to human review
    unsupported = analysis.get("unsupported_claims", [])
    suggested_risk = analysis.get("risk_level", "MEDIUM")
    
    routing_status = "PENDING_REVIEW"
    if suggested_risk == "HIGH" or len(unsupported) > 0:
        routing_status = "ESCALATED"
    elif suggested_risk == "LOW":
        routing_status = "AUTO_APPROVED"

    # Create audit trail in Database
    db_audit = CaseAudit(
        case_id=case_in.case_id,
        risk_level=suggested_risk,
        summary=analysis.get("reasoning"),
        status=routing_status,
        policy_sources=analysis.get("matched_policies"),
        unsupported_claims=unsupported,
        latency_ms=latency_ms
    )
    db.add(db_audit)
    db.commit()
    db.refresh(db_audit)

    return {
        "case_id": db_audit.case_id,
        "suggested_risk_level": db_audit.risk_level,
        "routing_status": db_audit.status,
        "unsupported_claims": db_audit.unsupported_claims,
        "latency_ms": db_audit.latency_ms,
        "summary": db_audit.summary
    }

@app.post("/feedback", status_code=status.HTTP_200_OK)
def log_reviewer_feedback(
    case_id: str,
    reviewer_id: str,
    corrected_risk: str,
    is_false_positive: bool,
    notes: str = None,
    db: Session = Depends(get_db)
):
    """
    Captures human-in-the-loop compliance reviewer feedback
    and updates the case audit status.
    """
    audit = db.query(CaseAudit).filter(CaseAudit.case_id == case_id).first()
    if not audit:
        raise HTTPException(status_code=404, detail="Case not found in audit logs.")

    # Record reviewer response
    feedback = ReviewerFeedback(
        case_id=case_id,
        reviewer_id=reviewer_id,
        corrected_risk_level=corrected_risk,
        is_false_positive=1 if is_false_positive else 0,
        feedback_notes=notes
    )
    db.add(feedback)

    # Update case status based on reviewer input
    audit.status = "APPROVED" if corrected_risk.upper() in ["LOW", "MEDIUM"] else "REJECTED"
    audit.risk_level = corrected_risk.upper()
    db.commit()

    return {"status": "Feedback logged", "updated_case_status": audit.status}

@app.get("/cases", response_model=List[Dict[str, Any]])
def list_cases(status_filter: str = None, db: Session = Depends(get_db)):
    """
    Retrieves all audit logs, with optional status filtering.
    """
    query = db.query(CaseAudit)
    if status_filter:
        query = query.filter(CaseAudit.status == status_filter.upper())
    results = query.all()
    
    return [
        {
            "case_id": c.case_id,
            "risk_level": c.risk_level,
            "status": c.status,
            "latency_ms": c.latency_ms,
            "created_at": c.created_at
        }
        for c in results
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
