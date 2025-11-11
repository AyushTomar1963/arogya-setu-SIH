"""
Data Ingestion Pipeline for Arogya Sahayak
Loads health documents, creates embeddings, and deploys to Vertex AI
"""

import os
import json
import time
import pickle
from datetime import datetime

from google.cloud import aiplatform, storage
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sklearn.feature_extraction.text import TfidfVectorizer
from vertexai.preview.language_models import TextEmbeddingModel

# Configuration
PROJECT_ID = "project-api-465507"
REGION = "asia-south1"
BUCKET_NAME = f"{PROJECT_ID}-arogya-chatbot-data"
UID = datetime.now().strftime("%m%d%H%M")

# Chunk configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100
BATCH_SIZE = 5

# Initialize GCP clients
aiplatform.init(project=PROJECT_ID, location=REGION)
storage_client = storage.Client(project=PROJECT_ID)

print("=" * 60)
print("AROGYA SAHAYAK - DATA INGESTION PIPELINE")
print("=" * 60)
print(f"Project: {PROJECT_ID}")
print(f"Region: {REGION}")
print(f"Bucket: {BUCKET_NAME}")
print(f"Timestamp: {UID}\n")


def load_documents(source_dir="rag_sources"):
    """Load PDF documents from directory"""
    print(f"Loading documents from ./{source_dir}...")
    loader = PyPDFDirectoryLoader(source_dir)
    documents = loader.load()
    print(f"✓ Loaded {len(documents)} document pages\n")
    return documents


def split_into_chunks(documents):
    """Split documents into chunks"""
    print(f"Splitting documents (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    chunks = text_splitter.split_documents(documents)
    print(f"✓ Created {len(chunks)} text chunks\n")
    return chunks


def train_tfidf_vectorizer(chunks):
    """Train TF-IDF vectorizer on chunks"""
    print("Training TF-IDF vectorizer...")
    all_chunk_texts = [chunk.page_content for chunk in chunks]
    vectorizer = TfidfVectorizer()
    vectorizer.fit(all_chunk_texts)

    # Save vectorizer for later use
    with open('tfidf_vectorizer.pkl', 'wb') as f:
        pickle.dump(vectorizer, f)

    print(f"✓ Vectorizer trained on {len(all_chunk_texts)} chunks")
    print("✓ Saved to tfidf_vectorizer.pkl\n")
    return vectorizer


def get_sparse_embedding(text, vectorizer):
    """Generate sparse TF-IDF embedding"""
    tfidf_vector = vectorizer.transform([text])
    return {
        "values": [float(val) for val in tfidf_vector.data],
        "dimensions": [int(dim) for dim in tfidf_vector.indices]
    }


def generate_embeddings(chunks, vectorizer):
    """Generate dense and sparse embeddings for all chunks"""
    print(f"Generating embeddings (batch_size={BATCH_SIZE})...")

    embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
    all_chunk_texts = [chunk.page_content for chunk in chunks]
    items_to_upload = []
    id_to_text = {}

    total_batches = (len(all_chunk_texts) + BATCH_SIZE - 1) // BATCH_SIZE

    for i in range(0, len(all_chunk_texts), BATCH_SIZE):
        batch_texts = all_chunk_texts[i:i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1

        try:
            batch_embeddings = embedding_model.get_embeddings(batch_texts)
        except Exception as e:
            print(f"  Error: {e}. Retrying in 60 seconds...")
            time.sleep(60)
            batch_embeddings = embedding_model.get_embeddings(batch_texts)

        for j, (text, embedding) in enumerate(zip(batch_texts, batch_embeddings)):
            chunk_index = i + j
            original_chunk = chunks[chunk_index]
            chunk_id = str(chunk_index)

            items_to_upload.append({
                "id": chunk_id,
                "embedding": embedding.values,
                "sparse_embedding": get_sparse_embedding(text, vectorizer),
                "restricts": [
                    {
                        "namespace": "source",
                        "allow": [original_chunk.metadata.get("source", "unknown")]
                    },
                    {
                        "namespace": "page",
                        "allow": [str(original_chunk.metadata.get("page", 0))]
                    }
                ],
                "text_content": text
            })

            id_to_text[chunk_id] = text

        print(f"  Batch {batch_num}/{total_batches} completed")
        time.sleep(1)

    print(f"✓ Generated embeddings for {len(items_to_upload)} chunks\n")
    return items_to_upload, id_to_text


def save_data(items_to_upload, id_to_text):
    """Save embeddings and ID mapping to files"""
    print("Saving data to files...")

    # Save embeddings
    items_file = "items.json"
    with open(items_file, "w", encoding="utf-8") as f:
        for item in items_to_upload:
            f.write(json.dumps(item) + "\n")
    print(f"✓ Saved embeddings to {items_file}")

    # Save ID to text mapping
    mapping_file = "rag_sources/id_to_text.json"
    os.makedirs("rag_sources", exist_ok=True)
    with open(mapping_file, "w", encoding="utf-8") as f:
        json.dump(id_to_text, f, ensure_ascii=False, indent=2)
    print(f"✓ Saved ID mapping to {mapping_file}\n")

    return items_file


def upload_to_gcs(file_path):
    """Upload data to Google Cloud Storage"""
    print("Uploading to Google Cloud Storage...")

    try:
        bucket = storage_client.create_bucket(BUCKET_NAME, location=REGION)
        print(f"✓ Created bucket: {BUCKET_NAME}")
    except Exception:
        bucket = storage_client.bucket(BUCKET_NAME)
        print(f"✓ Using existing bucket: {BUCKET_NAME}")

    blob = bucket.blob(file_path)
    blob.upload_from_filename(file_path)

    bucket_uri = f"gs://{BUCKET_NAME}"
    print(f"✓ Uploaded to {bucket_uri}\n")
    return bucket_uri


def create_vector_index(bucket_uri, vectorizer):
    """Create and deploy Vertex AI Vector Search index"""
    print("Creating Vertex AI Vector Search index...")
    print("⏰ This will take 30-40 minutes. Please be patient.\n")

    # Create index endpoint
    print("Creating index endpoint...")
    index_endpoint = aiplatform.MatchingEngineIndexEndpoint.create(
        display_name=f"arogya-sahayak-endpoint-{UID}",
        public_endpoint_enabled=True,
    )
    print(f"✓ Endpoint created: {index_endpoint.display_name}")

    # Create hybrid index
    print("Creating hybrid index...")
    hybrid_index = aiplatform.MatchingEngineIndex.create_tree_ah_index(
        display_name=f"arogya-sahayak-hybrid-index-{UID}",
        contents_delta_uri=bucket_uri,
        dimensions=768,
        approximate_neighbors_count=10,
        sparse_vector_config={"dimensions": len(vectorizer.get_feature_names_out())}
    )
    print(f"✓ Index created: {hybrid_index.display_name}")

    # Deploy index
    print("\nDeploying index to endpoint...")
    print("⏰ This step takes 30-40 minutes.")
    print("Monitor progress at: GCP Console > Vertex AI > Vector Search\n")

    deployed_index_id = f"deployed_hybrid_index_{UID}"
    hybrid_index.deploy(
        deployed_index_id=deployed_index_id,
        machine_type="e2-standard-2"
    )

    print("\n" + "=" * 60)
    print("DEPLOYMENT STARTED SUCCESSFULLY!")
    print("=" * 60)
    print(f"Endpoint: {index_endpoint.resource_name}")
    print(f"Index: {hybrid_index.resource_name}")
    print(f"Deployed Index ID: {deployed_index_id}")
    print("\nUpdate ragpipeline.py with these values:")
    print(f"INDEX_ENDPOINT_ID = \"{index_endpoint.resource_name}\"")
    print(f"DEPLOYED_INDEX_ID = \"{deployed_index_id}\"")
    print("=" * 60)


def main():
    """Run the complete data ingestion pipeline"""
    try:
        # Load and process documents
        documents = load_documents()
        chunks = split_into_chunks(documents)
        vectorizer = train_tfidf_vectorizer(chunks)

        # Generate embeddings
        items, id_to_text = generate_embeddings(chunks, vectorizer)

        # Save and upload
        items_file = save_data(items, id_to_text)
        bucket_uri = upload_to_gcs(items_file)

        # Create vector index
        create_vector_index(bucket_uri, vectorizer)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    main()
