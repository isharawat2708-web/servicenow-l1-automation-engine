from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import os

# 1. Initialize the FastAPI application
app = FastAPI(
    title="ServiceNow L1 Automation Engine",
    description="A production-ready NLP microservice for automated ticket routing.",
    version="1.0.0"
)

# 2. Define the expected incoming JSON structure using Pydantic
class TicketRequest(BaseModel):
    description: str

# 3. Path to the trained ML model
MODEL_PATH = "models/l1_routing_model.pkl"

# Global variable to hold the model in memory
model = None

@app.on_event("startup")
def load_model():
    """Loads the ML model artifact once when the web server starts up."""
    global model
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print("🎯 ML Model artifact successfully loaded into web memory.")
    else:
        print(f"❌ Critical Error: Model file not found at {MODEL_PATH}")
        raise RuntimeError("Model artifact missing.")

# 4. Define a basic health check endpoint
@app.get("/")
def home():
    return {"status": "online", "service": "ServiceNow L1 Router"}

# 5. Define the core prediction endpoint (POST request)
@app.post("/predict")
def route_ticket(ticket: TicketRequest):
    """
    Accepts a raw ticket description, passes it to the ML pipeline, 
    and returns the predicted operational assignment group.
    """
    if not ticket.description.strip():
        raise HTTPException(status_code=400, detail="Ticket description cannot be empty.")
    
    try:
        # Pass the incoming string into the serialized pipeline
        # The pipeline automatically handles TF-IDF vectorization and classification
        predicted_group = model.predict([ticket.description])[0]
        
        return {
            "success": True,
            "input_text": ticket.description[:100] + "...", # Truncate for log safety
            "predicted_assignment_group": predicted_group
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction engine failure: {str(e)}")