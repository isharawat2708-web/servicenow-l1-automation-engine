import os
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct
from openai import OpenAI

# 1. Initialize Clients
# Note: Set your OPENAI_API_KEY environment variable or paste it directly below if testing with real embeddings
# os.environ["OPENAI_API_KEY"] = "your-actual-api-key"

qdrant_client = QdrantClient(host="localhost", port=6333)

def get_embedding(text):
    """Generates an embedding vector using OpenAI's API. 
    If no API key is present, returns a deterministic dummy vector for testing."""
    if not os.environ.get("OPENAI_API_KEY"):
        # Return a dummy list of 1536 floats if no API key is provided so the pipeline doesn't crash
        import numpy as np
        rng = np.random.default_rng(seed=hash(text) % 2**32)
        return rng.uniform(-1, 1, 1536).tolist()
    
    openai_client = OpenAI()
    response = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def ingest_csa_document(file_path):
    print(f"Reading document: {file_path}...")
    with open(file_path, "r") as f:
        content = f.read()

    # Simple semantic chunking: Split by double newlines (paragraphs)
    chunks = [chunk.strip() for chunk in content.split("\n\n") if chunk.strip()]
    
    points = []
    for idx, chunk in enumerate(chunks):
        print(f"Processing chunk {idx + 1}/{len(chunks)}...")
        
        # Vectorize the text block
        vector = get_embedding(chunk)
        
        # Extract metadata tags based on what paragraph contains
        clause_type = "general"
        if "Minimum Transfer Amount" in chunk or "MTA" in chunk:
            clause_type = "mta_thresholds"
        elif "Haircut" in chunk or "Eligible Collateral" in chunk:
            clause_type = "collateral_rules"
        elif "Dispute" in chunk:
            clause_type = "dispute_resolution"

        # Create a Qdrant 'Point' (Vector + Payload metadata)
        point = PointStruct(
            id=idx,
            vector=vector,
            payload={
                "agreement_id": "CSA_BANKA_COUNTERPARTYZ_2026",
                "text": chunk,
                "clause_category": clause_type
            }
        )
        points.append(point)

    # Upsert into local Qdrant container
    print("Uploading elements to Qdrant...")
    qdrant_client.upsert(
        collection_name="csa_clauses",
        wait=True,
        points=points
    )
    print("✅ Successfully vectorized and ingested legal document into Qdrant!")

if __name__ == "__main__":
    ingest_csa_document("sample_csa.txt")