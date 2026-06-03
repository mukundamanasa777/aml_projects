# Reusable Multi-Agent Engineering Framework for Enterprise APIs

This repository provides a standardized engineering blueprint and reusable components for building production-grade multi-agent systems. It is based on **LangGraph** and standardizes API contracts, tool registry architectures, unit testing, and CI/CD pipelines.

## Framework Architecture

```mermaid
graph TD
    A[Agent State] --> B{LangGraph Control Flow}
    B -->|Tool Node| C[Tool Registry]
    C -->|API Calls| D[Enterprise REST API]
    B -->|Model Call| E[LLM Provider Wrapper]
    B -->|Human-in-the-Loop| F[State Checkpoint/Pause]
    F -->|Approve/Inject| B
```

## Core Features

1. **Standardized Agent Definitions**: Reusable LangGraph state configurations and control flow blueprints.
2. **Modular Tool Registry**: Easy decorator pattern to wrap, validate, and register tools for enterprise APIs.
3. **Structured Prompt Contracts**: Strict Pydantic models mapping user/system prompts and enforcing schema validations.
4. **Resiliency & Human Checkpoints**: Native state persistence (checkpoints) enabling pause-and-resume workflows for human approval.
5. **Robust CI/CD Pipeline**: Pre-configured GitHub Actions workflow verifying unit tests, code formatting, and deploy runbooks.

## Project Structure

* `framework/agent.py`: Agent state, graph builder, and state persistence setups.
* `framework/tools.py`: Declarative tool registry system and mock enterprise API wrappers.
* `framework/prompts.py`: Schema validation objects and prompt templates.
* `tests/test_agent.py`: Pytest assertions checking graph routing, tool chaining, and schema validation.
* `.github/workflows/ci-cd.yml`: Integration workflow.
* `requirements.txt`: Project requirements.

## Setup & Running

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Tests**:
   ```bash
   pytest
   ```
