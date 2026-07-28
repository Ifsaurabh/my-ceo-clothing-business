from pinecone import Pinecone
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


load_dotenv()
pine_client = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
embed_model = SentenceTransformer('all-MiniLM-L6-v2')
index = pine_client.Index("my-ceo-knowledge")


def retrieve_context(question:str, namespace:str, top_k: int = 5) -> str:
    query_embedding = embed_model.encode(question).tolist()
    result = index.query(
        vector= query_embedding,
        namespace= namespace,
        top_k=top_k,
        include_metadata=True
    )
    #extract and combine
    chunk_text = [match["metadata"]["text"] for match in result["matches"]]
    combined_context  = "\n\n".join(chunk_text)
    return combined_context