# AML Compliance & Generative AI Projects

This repository contains four enterprise-grade AI and compliance projects leveraging LLMs (Gemini, OpenAI, Vertex AI), agent frameworks (LangChain, LangGraph), data evaluations, and streaming data pipelines.

## Project Directory

1. **[AML Compliance Agent](./aml_compliance_agent/)**:
   * *Description*: A FastAPI multi-agent workflow engineered to triage compliance cases, retrieve policy evidence, analyze attributes, generate risk summaries, and run claim validation guardrails.
   * *Stack*: ADK-Style Agents, LangChain, Gemini, FastAPI, SQL.

2. **[Enterprise GenAI Guardrail Toolkit](./genai_guardrail_toolkit/)**:
   * *Description*: A Model Risk Management (MRM) toolkit to evaluate prompt regressions, response groundedness, citation coverage, toxicity/safety, and PII data leakage against a Golden Dataset. Generates reports optimized for Power BI dashboards.
   * *Stack*: Python, RAG, Golden Datasets, Evaluation framework.

3. **[Real-Time AI Pipeline](./realtime_ai_pipeline/)**:
   * *Description*: An event-driven streaming service layer consuming transactions from Apache Kafka, invoking LLM tools, running compliance rules, and streaming alerts to dashboards via WebSockets.
   * *Stack*: FastAPI, WebSockets, Apache Kafka, Docker, Kubernetes.

4. **[Reusable Multi-Agent Engineering Framework](./multi_agent_framework/)**:
   * *Description*: Reusable engineering templates for multi-agent systems. Standardizes prompt contracts, API wrappers, decorator-based tool registries, human-in-the-loop checkpoint parameters, and CI/CD pipelines.
   * *Stack*: Python, LangGraph, Tool Chaining, Pytest, GitHub Actions.
