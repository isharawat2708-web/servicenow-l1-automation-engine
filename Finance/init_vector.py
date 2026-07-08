from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

def init_vector_db():
    try:
        # Connect to local Qdrant container
        client = QdrantClient(host="localhost", port=6333)

        collection_name = "csa_clauses"

        # Check if collection already exists
        if client.collection_exists(collection_name):
            print(f"Collection '{collection_name}' already exists.")
            return

        # Create the collection with 1536 dimensions
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=1536, 
                distance=Distance.COSINE
            ),
        )
        print(f"✅ Qdrant collection '{collection_name}' created successfully!")

    except Exception as e:
        print(f"❌ Error initializing Qdrant: {e}")

if __name__ == "__main__":
    init_vector_db()