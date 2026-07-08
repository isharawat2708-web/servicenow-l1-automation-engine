import os
import time
import logging
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import joblib

# 1. Configure the Logging System
LOG_FILE = "data/production.log"
os.makedirs("data", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),      # Writes logs to a file
        logging.StreamHandler()             # Prints logs to your active terminal
    ]
)
logger = logging.getLogger("l1_router")

# 2. Initialize FastAPI App
app = FastAPI(
    title="ServiceNow L1 Automation Engine",
    version="1.1.0"
)

class TicketRequest(BaseModel):
    description: str

MODEL_PATH = "models/l1_routing_model.pkl"
model = None

@app.on_event("startup")
def load_model():
    global model
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        logger.info(f"SUCCESS: ML Model artifact successfully loaded from {MODEL_PATH}")
    else:
        logger.critical(f"FAILURE: Model file missing at {MODEL_PATH}")
        raise RuntimeError("Model artifact missing.")

# 3. Production Middleware: Performance & Latency Tracker
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Intercepts every incoming HTTP request to measure execution performance."""
    start_time = time.time()
    
    # Process the request and get the response
    response = await call_next(request)
    
    # Calculate duration in milliseconds
    process_time = (time.time() - start_time) * 1000
    
    # Log the network metrics
    logger.info(
        f"Method: {request.method} | Status: {response.status_code} "
        f"| Path: {request.url.path} | Latency: {process_time:.2f}ms"
    )
    return response

# 4. Endpoints
@app.get("/")
def home():
    return {"status": "online"}

@app.post("/predict")
def route_ticket(ticket: TicketRequest):
    if not ticket.description.strip():
        logger.warning("BAD REQUEST: User submitted an empty ticket description.")
        raise HTTPException(status_code=400, detail="Ticket description cannot be empty.")
    
    try:
        # Measure pure model inference time
        inference_start = time.time()
        predicted_group = model.predict([ticket.description])[0]
        inference_duration = (time.time() - inference_start) * 1000
        
        # Log the payload audit and model decision
        logger.info(
            f"INFERENCE SUCCESS | Input Sample: '{ticket.description[:40]}...' "
            f"| Predicted Group: [{predicted_group}] | Compute Time: {inference_duration:.2f}ms"
        )
        
        return {
            "success": True,
            "predicted_assignment_group": predicted_group
        }
        
    except Exception as e:
        # CRITICAL: Capture the exact exception and log it so it's searchable
        logger.error(f"INFERENCE FAILURE: Unexpected error during pipeline processing. Details: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal prediction engine failure.")python3 -m uvicorn Code.main:app --reload