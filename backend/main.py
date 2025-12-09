from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from core.database import connect_db, close_db
from api.routes import orders, tracking, pricing, agents, auth, delivery, courier, analytics, driver_auth
from core.websocket import manager
from core.error_handler import validation_exception_handler, general_exception_handler
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Multi-Agent Delivery System")

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    try:
        await connect_db()
        logger.info("✓ Connected to MongoDB")
    except Exception as e:
        logger.error(f"✗ MongoDB connection failed: {e}")
        logger.info("Install MongoDB: choco install mongodb")
        logger.info("Start MongoDB: net start MongoDB")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    await close_db()

app.include_router(auth.router)
app.include_router(driver_auth.router)
app.include_router(orders.router)
app.include_router(tracking.router)
app.include_router(pricing.router)
app.include_router(agents.router)
app.include_router(delivery.router)
app.include_router(courier.router)
app.include_router(analytics.router)

@app.get("/")
def root():
    return {"message": "Multi-Agent Delivery System API"}

@app.websocket("/ws/tracking")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast({"type": "tracking_update", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    print("Starting Multi-Agent Delivery System API...")
    print("Backend running on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
