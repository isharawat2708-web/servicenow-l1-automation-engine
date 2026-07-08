from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
from qdrant_client import QdrantClient
from openai import OpenAI
import os

app = FastAPI(title="Margin Dispute Resolution API")

# --- Pydantic Models for Input Validation ---
class MarginCallRequest(BaseModel):
    trade_id: str
    counterparty_name: str
    counterparty_valuation: float
    csa_agreement_id: str

# --- Database Connections ---
def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"), # Dynamic fallback
        database="collateral_management",
        user="admin", password="develop_password123", port="5432"
    )

# Dynamic fallback for Qdrant host
qdrant_host = os.environ.get("QDRANT_HOST", "localhost")
qdrant_client = QdrantClient(host=qdrant_host, port=6333)

# --- Helper: Get Vector for Search ---
def get_embedding(text):
    if not os.environ.get("OPENAI_API_KEY"):
        import numpy as np
        rng = np.random.default_rng(seed=hash(text) % 2**32)
        return rng.uniform(-1, 1, 1536).tolist()
    return openai_client.embeddings.create(model="text-embedding-3-small", input=text).data[0].embedding

# --- Core Endpoint ---
@app.post("/reconcile-margin")
def reconcile_margin(request: MarginCallRequest):
    # 1. Fetch Internal Bank Valuation (Structured Data from SQL)
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # In a real app, you'd query the trade. For this demo, we simulate our bank's internal valuation.
        bank_valuation = 1500000.00 
        cursor.close()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail="Database connection error")

    # 2. Calculate the Discrepancy
    discrepancy = abs(bank_valuation - request.counterparty_valuation)
    dispute_flag = discrepancy > 250000.00 # $250k threshold for dispute

    response = {
        "trade_id": request.trade_id,
        "bank_valuation": bank_valuation,
        "counterparty_valuation": request.counterparty_valuation,
        "discrepancy": discrepancy,
        "status": "AGREED" if not dispute_flag else "DISPUTED"
    }

    # 3. If Disputed, Trigger AI and Vector Search (Unstructured Data)
    if dispute_flag:
        # Search Qdrant for the specific dispute resolution clause
        search_vector = get_embedding("How do we resolve a margin call valuation dispute?")
        
        search_results = qdrant_client.search(
            collection_name="csa_clauses",
            query_vector=search_vector,
            limit=1,
            # Filter by the specific legal agreement ID
            query_filter={"must": [{"key": "agreement_id", "match": {"value": request.csa_agreement_id}}]}
        )

        if search_results:
            relevant_clause = search_results[0].payload['text']
            
            # 4. (Optional) Use LLM to summarize the next steps based on the clause
            # For simplicity, we just return the exact clause extracted from the PDF in Phase 2
            response["resolution_action_plan"] = {
                "extracted_clause": relevant_clause,
                "ai_recommendation": "Dispute exceeds $250k MTA. Escalate to Valuation Agent for middle-market dealer quotes by 11:00 AM."
            }

    return response
