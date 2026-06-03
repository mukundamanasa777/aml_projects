import asyncio
import threading
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List
from realtime_ai_pipeline.kafka_worker import ResilientKafkaWorker

app = FastAPI(
    title="Real-Time AI Streaming Pipeline",
    description="FastAPI service utilizing WebSockets to broadcast recommendations and running background event consumers.",
    version="1.0.0"
)

# Manage WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                # Remove stale connections automatically
                self.disconnect(connection)

manager = ConnectionManager()
worker = ResilientKafkaWorker()

@app.on_event("startup")
def start_background_kafka_worker():
    # Run the Kafka consumer loop in a separate thread so it doesn't block the ASGI loop
    thread = threading.Thread(target=worker.start_loop, daemon=True)
    thread.start()

@app.on_event("shutdown")
def stop_background_kafka_worker():
    worker.stop()

@app.get("/health")
def health_check():
    return {"status": "healthy", "kafka_loop_active": worker.running}

@app.websocket("/ws/compliance")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket connection handler for streaming real-time alerts to frontend dashboards."""
    await manager.connect(websocket)
    try:
        # Keep connection open and send periodic updates
        while True:
            # We can read messages from clients if they send configs/queries
            data = await websocket.receive_text()
            # Respond to ping or customize search
            await websocket.send_json({
                "status": "received",
                "echo": data,
                "msg": "Use this connection to listen for compliance alerts."
            })
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)

# Helper function to trigger WS broadcast from elsewhere in the system
async def broadcast_alert(alert_payload: dict):
    await manager.broadcast(str(alert_payload))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8001, reload=True)
