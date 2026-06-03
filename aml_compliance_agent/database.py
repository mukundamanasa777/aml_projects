import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./compliance_cases.db")

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class CaseAudit(Base):
    __tablename__ = "case_audits"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String(50), unique=True, index=True, nullable=False)
    risk_level = Column(String(20), nullable=False)
    summary = Column(Text, nullable=True)
    status = Column(String(30), default="PENDING_REVIEW")  # PENDING_REVIEW, APPROVED, REJECTED, ESCALATED
    policy_sources = Column(JSON, nullable=True)  # List of policy docs matched
    unsupported_claims = Column(JSON, nullable=True)  # List of violations detected
    latency_ms = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ReviewerFeedback(Base):
    __tablename__ = "reviewer_feedback"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String(50), index=True, nullable=False)
    reviewer_id = Column(String(50), nullable=False)
    feedback_notes = Column(Text, nullable=True)
    corrected_risk_level = Column(String(20), nullable=True)
    is_false_positive = Column(Integer, default=0)  # 1 for Yes, 0 for No
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
