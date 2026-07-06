# imports --------------------------------------------------------
from pinecone import Pinecone, ServerlessSpec
import os
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from knowledge_sources import KNOWLEDGE_SOURCES
from langchain_community.document_loaders import WebBaseLoader, PyPDFLoader


# Setup ------------------------------------------------------
load_dotenv()
pine_client = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))


# Index setup ------------------------------------------------------
existing_indexes = [idx["name"] for idx in pine_client.list_indexes()]
if "my-ceo-knowledge" not in existing_indexes:
    pine_client.create_index(
        name="my-ceo-knowledge",
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1"))



# loading data from knowledge sources ------------------------------------------------------
def load_data_from_sources(knowledge_sources):
    data = []
    failed_sources = []

    for source in knowledge_sources:
        try:
            if source['source_type'] == 'web':
                loader = WebBaseLoader(source['url'])
                documents = loader.load()
            elif source['source_type'] == 'pdf':
                loader = PyPDFLoader(source['url'])
                documents = loader.load()
            else:
                raise ValueError(f"Unsupported source type: {source['source_type']}")

            # Combine all pages/documents into ONE string before appending
            combined_content = "\n".join([doc.page_content for doc in documents])

            data.append({
                "content": combined_content,
                "category": source.get('category', 'general'),
                "description": source.get('description', '')
            })

        except Exception as e:
            print(f"⚠️  Failed to load {source['url']}: {e}")
            failed_sources.append(source['url'])
            continue

    print(f"\n✅ Loaded {len(data)} sources successfully. ❌ Failed: {len(failed_sources)}")
    if failed_sources:
        print("Failed URLs:")
        for url in failed_sources:
            print(f"  - {url}")

    return data



# embedding model ------------------------------------------------------
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

# Chunking setup ------------------------------------------------------
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100,
    separators=["\n\n", "\n", " ", ""]
)

# Chunks ------------------------------------------------------
documents = load_data_from_sources(KNOWLEDGE_SOURCES)

all_chunks = []
for source_idx, item in enumerate(documents):
    chunks = text_splitter.split_text(item['content'])
    for chunk_idx, chunk in enumerate(chunks):
        all_chunks.append({
            "id": f"source_{source_idx}_chunk_{chunk_idx}",
            "content": chunk,
            "category": item['category'],
            "description": item['description']
        })


# conneting to pine index ------------------------------------------------------
index = pine_client.Index("my-ceo-knowledge")

# Upsert chunks into Pinecone index ------------------------------------------------------
for chunk in all_chunks:
    embedding = embed_model.encode(chunk['content'])
    index.upsert(
        vectors=[{
            "id": chunk['id'],
            "values": embedding.tolist(),
            "metadata": {"category": chunk['category'], "description": chunk['description'], "text": chunk['content']}
        }],
        namespace=chunk['category']
    )

print(f"\n🎉 Ingestion complete — {len(all_chunks)} chunks upserted into Pinecone.")