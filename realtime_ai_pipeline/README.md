# Real-Time AI Pipeline for Streaming and Event-Driven Workflows

This project contains the service layer designed to process streaming transaction events, invoke LLM intelligence, apply quick business validations, and broadcast structured recommendations in real-time.

## System Architecture

```mermaid
graph LR
    A[Kafka Transaction Events] --> B[Kafka Consumer Worker]
    B --> C[LLM Recommendation Engine]
    C --> D[Business Validations]
    D --> E[Kafka Producer Alerts]
    D --> F[WebSocket Clients]
```

## Key Features

1. **Kafka Event-Driven Processing**: Subscribes to input transaction topics and publishes alerts/recommendations to output topics.
2. **WebSocket & REST Delivery**: Exposes WebSocket endpoints for real-time dashboard notifications and fallback REST APIs for synchronous requests.
3. **Resilience & Fault Tolerance**: Implements retry strategies with exponential backoff (via `tenacity`), connection timeouts, backpressure handling, and structured JSON logs.
4. **Cloud-Native Deployment**: Package contains a multi-stage `Dockerfile` and standard Kubernetes deployment configurations.

## Project Structure

* `app.py`: FastAPI server serving WebSocket streams and REST validation endpoints.
* `kafka_worker.py`: Background event loop thread managing Kafka consumption, LLM orchestration, and retry logic.
* `Dockerfile`: Container configuration.
* `deployment.yaml`: Kubernetes Deployment, Service, and ConfigMap specifications.
* `requirements.txt`: Project requirements.

## Setup & Running

1. **Start Apache Kafka**: Ensure you have Kafka running locally or have a connection string to Confluent Cloud.
2. **Configure Environment**:
   ```env
   KAFKA_BOOTSTRAP_SERVERS=localhost:9092
   KAFKA_INPUT_TOPIC=transactions
   KAFKA_OUTPUT_TOPIC=compliance_alerts
   GEMINI_API_KEY=your_gemini_key
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Streaming Application**:
   ```bash
   python app.py
   ```
