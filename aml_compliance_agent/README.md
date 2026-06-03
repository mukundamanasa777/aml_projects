# AML Compliance Agent for Case Triage and Evidence Summaries

This repository contains an ADK-Style Multi-Agent system engineered to automate compliance case triage, retrieve relevant policy documents, compile risk summaries, apply strict validation guardrails, and facilitate human-in-the-loop review.

## System Architecture

```mermaid
graph TD
    A[Incoming Transaction/Case] --> B(FastAPI Endpoint)
    B --> C{Triage Agent}
    C -->|Low/Medium Risk| D[Policy Retriever Agent]
    C -->|High Risk / Escalated| E[Human Reviewer Queue]
    D --> F[Evidence summarization & Risk Report]
    F --> G[Validation & Guardrail Checker]
    G -->|Valid| H[Save Audit Trail & SQL Database]
    G -->|Invalid / High Ambiguity| E
    E --> I[Reviewer Feedback Capture]
    I --> H
```

## Key Features

1. **Multi-Agent Workflow**: Powered by LangChain, utilizing a routing agent, policy retriever agent, and validation agent.
2. **Policy Evidence Retrieval**: Matches incoming transaction details against internal policy documentation to verify compliance steps.
3. **Structured Validation**: Uses Pydantic JSON schemas and semantic validators to prevent hallucinations and identify unsupported claims.
4. **Audit and Feedback Loop**: Stores cases, audit traces, and compliance reviewer feedback in a local SQL database to refine LLM instructions over time.

## Project Structure

* `main.py`: FastAPI server exposing case triage endpoints and feedback loops.
* `agents.py`: Orchestrates individual agents, prompts, and chains.
* `database.py`: Handles database models (SQLAlchemy) and audit logging.
* `guardrails.py`: Contains output parsing schemas, input/output validation, and claim verification.
* `requirements.txt`: Python package requirements.

## Setup & Running

1. **Configure Environment Variables**:
   Create a `.env` file and specify your Gemini API Key:
   ```env
   GEMINI_API_KEY=your-gemini-api-key
   DATABASE_URL=sqlite:///./compliance_cases.db
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the FastAPI Application**:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

4. **Verify the API**:
   Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser to view the interactive Swagger documentation.
