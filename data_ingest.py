# import os
# import json
# from datetime import datetime
# import time

# from google.cloud import aiplatform, storage
# from langchain_community.document_loaders import PyPDFDirectoryLoader
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from sklearn.feature_extraction.text import TfidfVectorizer
# from vertexai.preview.language_models import TextEmbeddingModel
# PROJECT_ID = "project-api-465507"  # 👈 Replace with your GCP project ID
# REGION = "asia-south1"             # 👈 Replace with your GCP region
# BUCKET_NAME = f"{PROJECT_ID}-arogya-chatbot-data" # A unique bucket name
# UID = datetime.now().strftime("%m%d%H%M")
# aiplatform.init(project=PROJECT_ID, location=REGION)
# storage_client = storage.Client(project=PROJECT_ID)

# print("Configuration loaded.")
# ###loading from pdf
# print("Loading documents from ./rag_sources...")
# loader = PyPDFDirectoryLoader("rag_sources/")
# documents = loader.load()
# print(f"Loaded {len(documents)} document pages.")

# print("Splitting documents into chunks...")
# text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
# chunks = text_splitter.split_documents(documents)
# print(f"Split into {len(chunks)} text chunks.")
# print("Training TF-IDF vectorizer for sparse embeddings...")
# all_chunk_texts = [chunk.page_content for chunk in chunks]
# vectorizer = TfidfVectorizer()
# vectorizer.fit(all_chunk_texts) # Train on our actual health data
# print("TF-IDF vectorizer trained.")

# def get_sparse_embedding(text: str):
#     tfidf_vector = vectorizer.transform([text])
#     return {
#         "values": [float(val) for val in tfidf_vector.data],
#         "dimensions": [int(dim) for dim in tfidf_vector.indices]
#     }
# print("Preparing data for upload...")
# embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004") # As per the lab

# items_to_upload = []
# for i, chunk in enumerate(chunks):
#     chunk_text = chunk.page_content
#     items_to_upload.append({
#         "id": str(i),
#         "embedding": embedding_model.get_embeddings([chunk_text])[0].values,
#         "sparse_embedding": get_sparse_embedding(chunk_text),
#         # Store the original text and source for later use!
#         "restricts": [
#             {"namespace": "source", "allow": [chunk.metadata.get("source", "unknown")]},
#             {"namespace": "page", "allow": [str(chunk.metadata.get("page", 0))]}
#         ],
#         "text_content": chunk_text # Storing the original text
#     })

# # Write to a local JSONL file
# jsonl_file_path = "items.json"
# with open(jsonl_file_path, "w") as f:
#     for item in items_to_upload:
#         f.write(json.dumps(item) + "\n")
# print(f"Data prepared and saved to {jsonl_file_path}")

# # --- 5. UPLOAD TO GOOGLE CLOUD STORAGE (GCS) ---
# print("Uploading data to Google Cloud Storage...")
# bucket = storage_client.create_bucket(BUCKET_NAME, location=REGION)
# blob = bucket.blob(jsonl_file_path)
# blob.upload_from_filename(jsonl_file_path)
# BUCKET_URI = f"gs://{BUCKET_NAME}"
# print(f"Data uploaded to {BUCKET_URI}")
import os
import json
from datetime import datetime
import time

from google.cloud import aiplatform, storage
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sklearn.feature_extraction.text import TfidfVectorizer
from vertexai.preview.language_models import TextEmbeddingModel

PROJECT_ID = "project-api-465507"  # 👈 Replace with your GCP project ID
REGION = "asia-south1"             # 👈 Replace with your GCP region
BUCKET_NAME = f"{PROJECT_ID}-arogya-chatbot-data" # A unique bucket name
UID = datetime.now().strftime("%m%d%H%M")
aiplatform.init(project=PROJECT_ID, location=REGION)
storage_client = storage.Client(project=PROJECT_ID)

print("Configuration loaded.")

# --- 1. LOAD DOCUMENTS ---
print("Loading documents from ./rag_sources...")
loader = PyPDFDirectoryLoader("rag_sources/")
documents = loader.load()
print(f"Loaded {len(documents)} document pages.")

# --- 2. SPLIT DOCUMENTS INTO CHUNKS ---
print("Splitting documents into chunks...")
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
chunks = text_splitter.split_documents(documents)
print(f"Split into {len(chunks)} text chunks.")

# --- 3. TRAIN TF-IDF VECTORIZER ---
print("Training TF-IDF vectorizer for sparse embeddings...")
all_chunk_texts = [chunk.page_content for chunk in chunks]
vectorizer = TfidfVectorizer()
vectorizer.fit(all_chunk_texts)
print("TF-IDF vectorizer trained.")

def get_sparse_embedding(text: str):
    tfidf_vector = vectorizer.transform([text])
    return {
        "values": [float(val) for val in tfidf_vector.data],
        "dimensions": [int(dim) for dim in tfidf_vector.indices]
    }

# --- 4. PREPARE DATA FOR UPLOAD (BATCHED EMBEDDINGS) ---
print("Preparing data for upload...")
embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")

items_to_upload = []
batch_size = 5  # Number of chunks per batch
all_chunks = [chunk.page_content for chunk in chunks]

print(f"Generating embeddings in batches of {batch_size}...")

for i in range(0, len(all_chunks), batch_size):
    batch_texts = all_chunks[i:i + batch_size]
    try:
        batch_embeddings = embedding_model.get_embeddings(batch_texts)
    except Exception as e:
        print(f"An error occurred during embedding: {e}")
        print("Waiting for 60 seconds before retrying...")
        time.sleep(60)
        batch_embeddings = embedding_model.get_embeddings(batch_texts)

    for j, (text, embedding) in enumerate(zip(batch_texts, batch_embeddings)):
        chunk_index = i + j
        original_chunk = chunks[chunk_index]
        items_to_upload.append({
            "id": str(chunk_index),
            "embedding": embedding.values,
            "sparse_embedding": get_sparse_embedding(text),
            "restricts": [
                {"namespace": "source", "allow": [original_chunk.metadata.get("source", "unknown")]},
                {"namespace": "page", "allow": [str(original_chunk.metadata.get("page", 0))]}
            ],
            "text_content": text
        })
    print(f"  Processed batch {i//batch_size + 1} / {len(all_chunks)//batch_size + 1}")
    time.sleep(1)  # Wait 1 second between batches

# --- 5. WRITE TO JSONL ---
jsonl_file_path = "items.json"
with open(jsonl_file_path, "w") as f:
    for item in items_to_upload:
        f.write(json.dumps(item) + "\n")
print(f"Data prepared and saved to {jsonl_file_path}")

# --- 6. UPLOAD TO GOOGLE CLOUD STORAGE (GCS) ---
print("Uploading data to Google Cloud Storage...")
try:
    bucket = storage_client.create_bucket(BUCKET_NAME, location=REGION)
except Exception as e:
    print(f"Bucket may already exist: {e}")
    bucket = storage_client.bucket(BUCKET_NAME)
blob = bucket.blob(jsonl_file_path)
blob.upload_from_filename(jsonl_file_path)
BUCKET_URI = f"gs://{BUCKET_NAME}"
print(f"Data uploaded to {BUCKET_URI}")

print("Creating and deploying Vertex AI Vector Search index...")

# Create the Index Endpoint (the server that will host the index)
my_index_endpoint = aiplatform.MatchingEngineIndexEndpoint.create(
    display_name=f"arogya-sahayak-endpoint-{UID}",
    public_endpoint_enabled=True,
)

# Create the Hybrid Index itself
my_hybrid_index = aiplatform.MatchingEngineIndex.create_tree_ah_index(
    display_name=f"arogya-sahayak-hybrid-index-{UID}",
    contents_delta_uri=BUCKET_URI,
    dimensions=768, # From text-embedding-005 model
    approximate_neighbors_count=10,
    # Enable sparse embeddings
    sparse_vector_config={"dimensions": len(vectorizer.get_feature_names_out())}
)

# Deploy the index to the endpoint (THIS WILL TAKE 30-40 MINUTES)
print("Deploying index to endpoint... This is the long part.")
my_hybrid_index.deploy(
    deployed_index_id=f"deployed_hybrid_index_{UID}",
    machine_type="e2-standard-2"
)

print("\n\n✅✅✅ DEPLOYMENT STARTED! ✅✅✅")
print("You can monitor the progress in the GCP Console under Vertex AI -> Vector Search -> Index Endpoints.")
print("While you wait, your team can start working on `rag_pipeline.py`.")