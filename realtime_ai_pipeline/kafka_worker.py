import os
import json
import time
import logging
from typing import Dict, Any
from tenacity import retry, wait_exponential, stop_after_attempt

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
)
logger = logging.getLogger("KafkaWorker")

# Try to import confluent_kafka, fall back to mock if not installed
try:
    from confluent_kafka import Consumer, Producer, KafkaError
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False
    logger.warning("confluent-kafka not found. Running in simulated Kafka mode.")

class ResilientKafkaWorker:
    def __init__(self):
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.input_topic = os.getenv("KAFKA_INPUT_TOPIC", "transactions")
        self.output_topic = os.getenv("KAFKA_OUTPUT_TOPIC", "compliance_alerts")
        self.running = False
        
        if KAFKA_AVAILABLE:
            self.consumer = Consumer({
                'bootstrap.servers': self.bootstrap_servers,
                'group.id': 'compliance-worker-group',
                'auto.offset.reset': 'earliest',
                'enable.auto.commit': False
            })
            self.producer = Producer({
                'bootstrap.servers': self.bootstrap_servers
            })
        else:
            self.consumer = None
            self.producer = None

    @retry(
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(5),
        reraise=True
    )
    def invoke_llm_with_retry(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Invokes LLM with retry controls and timeout parameters."""
        logger.info(f"Invoking LLM for Case {payload.get('case_id')}")
        
        # Simulate quick processing or LLM call (e.g. Gemini)
        # If simulated fail is requested, raise exception to trigger retry
        if payload.get("test_fail"):
            raise ConnectionError("Simulated LLM API Timeout")
            
        return {
            "case_id": payload.get("case_id"),
            "risk_score": payload.get("customer_risk_score", 50),
            "recommendation": "AUTO_APPROVE" if payload.get("customer_risk_score", 50) < 70 else "ESCALATE",
            "evaluated_at": time.time()
        }

    def apply_business_validations(self, payload: Dict[str, Any], recommendation: Dict[str, Any]) -> Dict[str, Any]:
        """Applies hard coded rules to override AI recommendations if needed."""
        # Sanction list check (hard block)
        source = payload.get("source_country", "").upper()
        if source in ["IRN", "PRK", "SYR"]:
            recommendation["recommendation"] = "IMMEDIATE_BLOCK"
            recommendation["notes"] = "Blocked due to sanctioned source country."
        return recommendation

    def process_message(self, message_val: str):
        try:
            payload = json.loads(message_val)
            case_id = payload.get("case_id", "UNKNOWN")
            
            # Step 1: Call LLM with retry logic
            recommendation = self.invoke_llm_with_retry(payload)
            
            # Step 2: Apply enterprise business rules
            final_rec = self.apply_business_validations(payload, recommendation)
            
            # Step 3: Produce to output topic
            self.produce_recommendation(case_id, final_rec)
            
        except Exception as e:
            logger.error(f"Failed to process message: {str(e)}")

    def produce_recommendation(self, key: str, value: Dict[str, Any]):
        if KAFKA_AVAILABLE and self.producer:
            self.producer.produce(
                self.output_topic,
                key=key,
                value=json.dumps(value).encode('utf-8'),
                callback=self._delivery_report
            )
            self.producer.flush()
        else:
            logger.info(f"SIMULATED KAFKA PRODUCER: Sent to {self.output_topic} -> {value}")

    def _delivery_report(self, err, msg):
        if err is not None:
            logger.error(f"Message delivery failed: {err}")
        else:
            logger.info(f"Message delivered to {msg.topic()} [{msg.partition()}]")

    def start_loop(self):
        self.running = True
        logger.info("Kafka worker loop started.")
        
        if KAFKA_AVAILABLE and self.consumer:
            self.consumer.subscribe([self.input_topic])
            try:
                while self.running:
                    msg = self.consumer.poll(timeout=1.0)
                    if msg is None:
                        continue
                    if msg.error():
                        if msg.error().code() == KafkaError._PARTITION_EOF:
                            continue
                        else:
                            logger.error(f"Consumer error: {msg.error()}")
                            break
                            
                    self.process_message(msg.value().decode('utf-8'))
                    self.consumer.commit(msg)
            finally:
                self.consumer.close()
        else:
            # Simulated polling loop
            simulated_messages = [
                '{"case_id": "SIM-KAFKA-01", "customer_risk_score": 45, "source_country": "USA"}',
                '{"case_id": "SIM-KAFKA-02", "customer_risk_score": 85, "source_country": "DEU"}',
                '{"case_id": "SIM-KAFKA-03", "customer_risk_score": 50, "source_country": "IRN"}'
            ]
            for msg in simulated_messages:
                if not self.running:
                    break
                logger.info(f"SIMULATED KAFKA CONSUMER: Polled from {self.input_topic}")
                self.process_message(msg)
                time.sleep(1.0)
            logger.info("Simulation run finished.")

    def stop(self):
        self.running = False
        logger.info("Stopping Kafka worker loop.")
