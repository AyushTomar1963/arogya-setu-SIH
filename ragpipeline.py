"""
RAG Pipeline for Arogya Sahayak
Hybrid search using dense (Vertex AI) and sparse (TF-IDF) embeddings
"""

import os
import sys
import json
import pickle
import openai
from google.cloud import aiplatform
from vertexai.preview.language_models import TextEmbeddingModel
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import StrOutputParser

# Configuration
PROJECT_ID = "project-api-465507"
REGION = "asia-south1"
INDEX_ENDPOINT_ID = (
    "projects/154508458210/locations/asia-south1/"
    "indexEndpoints/1506682773774008320"
)
DEPLOYED_INDEX_ID = "deployed_hybrid_index_09292340"

# Set up Google Cloud credentials path
if sys.platform.startswith('win') and os.getenv('APPDATA'):
    ADC_PATH = os.path.join(
        os.getenv('APPDATA'),
        'gcloud',
        'application_default_credentials.json'
    )
else:
    ADC_PATH = os.path.expanduser(
        "~/.config/gcloud/application_default_credentials.json"
    )

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = ADC_PATH
os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
os.environ["CLOUDSDK_CORE_PROJECT"] = PROJECT_ID

print(f"Looking for ADC file at: {ADC_PATH}")
print(f"ADC file exists: {os.path.exists(ADC_PATH)}")

# Set OpenAI API Key
openai.api_key = os.environ.get("OPENAI_API_KEY")
if not openai.api_key:
    raise ValueError("OPENAI_API_KEY environment variable is not set")

# Load TF-IDF vectorizer
print("Loading TF-IDF vectorizer...")
try:
    with open('tfidf_vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
    print("TF-IDF vectorizer loaded")
except FileNotFoundError as e:
    print(f"Error: tfidf_vectorizer.pkl not found: {e}")
    raise

# Load ID to text mapping
try:
    with open("rag_sources/id_to_text.json", "r", encoding="utf-8") as f:
        id_to_text = json.load(f)
    print("ID to text mapping loaded")
except Exception as e:
    print(f"Error loading ID mapping: {e}")
    raise

# Initialize Vertex AI
try:
    aiplatform.init(project=PROJECT_ID, location=REGION)
    print(f"AI Platform SDK initialized for project: {PROJECT_ID}")

    embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
    print("TextEmbeddingModel loaded")
except Exception as e:
    print(f"Error initializing Vertex AI: {e}")
    raise

# Initialize LLM
try:
    llm = ChatOpenAI(model="gpt-4", temperature=0.2)
    print("ChatOpenAI LLM initialized")
except Exception as e:
    print(f"Error initializing ChatOpenAI: {e}")
    llm = None

# LLM prompt template
PROMPT_TEMPLATE = """
You are a helpful and respectful public health assistant named Arogya Sahayak.
You provide accurate health information based on official government guidelines
and medical sources. Always prioritize safety and recommend consulting healthcare
professionals for serious concerns.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

prompt = PromptTemplate(
    template=PROMPT_TEMPLATE,
    input_variables=["context", "question"]
)


def get_dense_embedding(text: str):
    """Generate dense embeddings using Vertex AI"""
    try:
        return embedding_model.get_embeddings([text])[0].values
    except Exception as e:
        print(f"Error generating dense embedding: {e}")
        raise


def get_sparse_embedding(text: str):
    """Generate sparse embeddings using TF-IDF"""
    try:
        tfidf_vector = vectorizer.transform([text])
        return {
            "values": [float(val) for val in tfidf_vector.data],
            "dimensions": [int(dim) for dim in tfidf_vector.indices]
        }
    except Exception as e:
        print(f"Error generating sparse embedding: {e}")
        raise


def retrieve_context(query_text: str) -> str:
    """
    Retrieve relevant context using hybrid vector search

    Args:
        query_text: User query

    Returns:
        Concatenated relevant text chunks
    """
    from google.cloud.aiplatform.matching_engine.matching_engine_index_endpoint import HybridQuery

    print(f"Retrieving context for: '{query_text}'")

    try:
        index_endpoint = aiplatform.MatchingEngineIndexEndpoint(
            index_endpoint_name=INDEX_ENDPOINT_ID
        )

        query_dense_emb = get_dense_embedding(query_text)
        query_sparse_emb = get_sparse_embedding(query_text)

        hybrid_query = HybridQuery(
            dense_embedding=query_dense_emb,
            sparse_embedding_dimensions=query_sparse_emb["dimensions"],
            sparse_embedding_values=query_sparse_emb["values"],
            rrf_ranking_alpha=0.5
        )

        response = index_endpoint.find_neighbors(
            deployed_index_id=DEPLOYED_INDEX_ID,
            queries=[hybrid_query],
            num_neighbors=3
        )

        result_ids = [str(match.id) for match in response[0]]
        retrieved_texts = [
            id_to_text.get(rid, f"[NO CHUNK FOR {rid}]")
            for rid in result_ids
        ]

        context = "\n".join(retrieved_texts)
        print(f"Retrieved {len(result_ids)} relevant chunks")
        return context

    except Exception as e:
        print(f"Error in retrieve_context: {e}")
        return ""


def get_rag_response(query: str) -> str:
    """
    Generate RAG response for user query

    Args:
        query: User's health-related question

    Returns:
        AI-generated response based on retrieved context
    """
    try:
        if llm is None:
            return "Sorry, the AI service is currently unavailable."

        print(f"Processing query: '{query}'")

        retrieved_context = retrieve_context(query)

        if not retrieved_context:
            return (
                "I couldn't find relevant information in my sources. "
                "Please try rephrasing your question or ask about a "
                "different health topic."
            )

        llm_chain = prompt | llm | StrOutputParser()
        response = llm_chain.invoke({
            "context": retrieved_context,
            "question": query
        })

        print("Response generated successfully")
        return response

    except Exception as e:
        print(f"Error in RAG pipeline: {e}")
        return (
            "I'm having trouble processing your request right now. "
            "Please try again later."
        )


def test_rag_pipeline():
    """Test the RAG pipeline with sample queries"""
    print("=" * 60)
    print("TESTING RAG PIPELINE")
    print("=" * 60)

    test_query = "What are the symptoms of dengue fever?"
    print(f"\nTest query: {test_query}")

    try:
        response = get_rag_response(test_query)
        print(f"\nResponse: {response}")
    except Exception as e:
        print(f"Error: {e}")

    print("=" * 60)


if __name__ == "__main__":
    test_rag_pipeline()
