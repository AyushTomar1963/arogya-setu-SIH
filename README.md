# Arogya Sahayak - AI Public Health Assistant

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Arogya Sahayak** (आरोग्य सहायक - "Health Companion" in Hindi) is an AI-powered WhatsApp chatbot that delivers verified public health information from official Indian government sources (Ministry of Health and Family Welfare, ICMR) directly to users through conversational interfaces.

## Overview

This project implements a Retrieval-Augmented Generation (RAG) pipeline using hybrid search (combining dense and sparse embeddings) to provide accurate, context-aware health information. The system supports bilingual communication in English and Hindi, making healthcare information accessible to a wider audience.

## Features

- **WhatsApp Integration**: Seamless interaction through WhatsApp using Twilio API
- **RAG Pipeline**: Hybrid search combining dense (Vertex AI) and sparse (TF-IDF) embeddings
- **Bilingual Support**: Automatic language detection and translation (English ↔ Hindi)
- **Verified Sources**: Information derived from official government health documents
- **Real-time Response**: FastAPI-based webhook for instant message processing
- **Scalable Architecture**: Google Cloud Platform infrastructure for production deployment

## Architecture

```
┌─────────────┐
│   WhatsApp  │
│    User     │
└──────┬──────┘
       │
       v
┌─────────────────────────────────────────────┐
│          Twilio WhatsApp API                │
└──────────────┬──────────────────────────────┘
               │
               v
┌─────────────────────────────────────────────┐
│        FastAPI Webhook (/webhook)           │
│              (app.py)                       │
└──────────────┬──────────────────────────────┘
               │
               v
┌─────────────────────────────────────────────┐
│     Translation Service (Optional)          │
│      Hindi ↔ English                        │
│         (translator.py)                     │
└──────────────┬──────────────────────────────┘
               │
               v
┌─────────────────────────────────────────────┐
│          RAG Pipeline                       │
│        (ragpipeline.py)                     │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │  Query Embedding Generation          │  │
│  │  - Dense: Vertex AI (text-embed-004) │  │
│  │  - Sparse: TF-IDF Vectorizer         │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │  Hybrid Vector Search                │  │
│  │  Vertex AI Matching Engine           │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │  LLM Response Generation             │  │
│  │  OpenAI GPT-4                        │  │
│  └──────────────────────────────────────┘  │
└──────────────┬──────────────────────────────┘
               │
               v
┌─────────────────────────────────────────────┐
│         Response to User                    │
└─────────────────────────────────────────────┘
```

## Tech Stack

### Backend Framework
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for production deployment

### AI/ML Components
- **Google Cloud Vertex AI**: Text embeddings (text-embedding-004)
- **OpenAI GPT-4**: Language model for response generation
- **LangChain**: RAG pipeline orchestration
- **scikit-learn**: TF-IDF vectorization for sparse embeddings

### Cloud Services
- **Google Cloud Platform**:
  - Vertex AI Matching Engine (Vector Search)
  - Cloud Storage (document storage)
  - Cloud Translation API (bilingual support)
- **Twilio**: WhatsApp Business API integration

### Data Processing
- **PyPDF**: PDF document parsing
- **RecursiveCharacterTextSplitter**: Document chunking

## Installation

### Prerequisites

1. **Python 3.10+**
2. **Google Cloud Project** with the following APIs enabled:
   - Vertex AI API
   - Cloud Storage API
   - Cloud Translation API
3. **Twilio Account** with WhatsApp Business API access
4. **OpenAI API Key**

### Setup Instructions

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/arogya-sahayak.git
cd arogya-sahayak
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Google Cloud Authentication**
```bash
# Install Google Cloud SDK
# https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth application-default login

# Set project
gcloud config set project YOUR_PROJECT_ID
```

5. **Set Environment Variables**

Create a `.env` file in the project root:

```env
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
GCP_REGION=asia-south1

# Vertex AI Configuration
INDEX_ENDPOINT_ID=projects/.../locations/.../indexEndpoints/...
DEPLOYED_INDEX_ID=deployed_hybrid_index_...

# OpenAI Configuration
OPENAI_API_KEY=sk-...

# Twilio Configuration (Optional for local testing)
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
```

6. **Prepare Data and Create Vector Index**

Place your health document PDFs in the `rag_sources/` directory, then run:

```bash
python data_ingest.py
```

This script will:
- Load PDFs from `rag_sources/`
- Split documents into chunks (1000 chars, 100 overlap)
- Generate dense and sparse embeddings
- Upload to Google Cloud Storage
- Create and deploy Vertex AI Vector Search index (takes 30-40 minutes)

7. **Run the Application**

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The server will start at `http://localhost:8000`

## Usage

### Testing Locally

You can test the RAG pipeline independently:

```bash
python ragpipeline.py
```

### WhatsApp Integration

1. **Configure Twilio Webhook**:
   - Go to Twilio Console > Messaging > Settings
   - Set webhook URL: `https://your-domain.com/webhook`
   - Method: POST

2. **Send a message** to your Twilio WhatsApp number

3. **First-time users** receive a welcome message with bot capabilities

4. **Subsequent messages** are processed through the RAG pipeline

### Example Queries

**English:**
- "What are the symptoms of dengue fever?"
- "How can I prevent malaria?"
- "What is the vaccination schedule for children?"

**Hindi:**
- "डेंगू बुखार के लक्षण क्या हैं?"
- "मलेरिया से कैसे बचा जा सकता है?"

## API Endpoints

### `GET /`
Health check endpoint

**Response:**
```json
{
  "message": "WhatsApp Echo Bot is running!"
}
```

### `POST /webhook`
Twilio WhatsApp webhook endpoint

**Request Parameters:**
- `Body` (Form): Message content
- `From` (Form): Sender's WhatsApp number

**Response:**
- TwiML formatted XML response with bot reply

## Project Structure

```
twilio-fastapi-lab/
├── app.py                      # FastAPI application with Twilio webhook
├── ragpipeline.py              # RAG pipeline implementation
├── data_ingest.py              # Data loading and index creation
├── translator.py               # Translation service wrapper
├── requirements.txt            # Python dependencies
├── dockerfile                  # Docker configuration
├── tfidf_vectorizer.pkl        # Trained TF-IDF model
├── items.json                  # Prepared embeddings data
├── rag_sources/                # Health document PDFs
│   ├── id_to_text.json        # Chunk ID to text mapping
│   └── latest_data.pdf        # Source documents
├── extract_chunks.ipynb        # Data exploration notebook
└── README.md                   # This file
```

## Configuration

### RAG Pipeline Parameters

**In `ragpipeline.py`:**
- `PROJECT_ID`: GCP project ID
- `REGION`: GCP region (default: asia-south1)
- `INDEX_ENDPOINT_ID`: Vertex AI index endpoint
- `DEPLOYED_INDEX_ID`: Deployed index identifier
- `num_neighbors`: Number of chunks to retrieve (default: 3)
- `rrf_ranking_alpha`: Hybrid search weight (0.5 = 50/50 dense/sparse)

**LLM Configuration:**
- Model: GPT-4
- Temperature: 0.2 (for more deterministic responses)

### Document Processing

**In `data_ingest.py`:**
- `chunk_size`: 1000 characters
- `chunk_overlap`: 100 characters
- `batch_size`: 5 embeddings per batch
- Embedding model: `text-embedding-004`

## Security Considerations

Credentials are read from environment variables (see `.env.example`); never commit a real `.env`. Before deploying to production:

1. **Never commit API keys** to version control
2. **Use environment variables** for all sensitive credentials:
   ```python
   openai.api_key = os.environ.get("OPENAI_API_KEY")
   ```
3. **Use Secret Manager** (Google Secret Manager, AWS Secrets Manager, etc.)
4. **Rotate keys regularly**
5. **Implement rate limiting** to prevent abuse
6. **Use HTTPS** for all webhook endpoints

## Deployment

### Using Docker

```bash
# Build image
docker build -t arogya-sahayak .

# Run container
docker run -p 8000:8000 --env-file .env arogya-sahayak
```

### Google Cloud Run

```bash
# Build and deploy
gcloud run deploy arogya-sahayak \
  --source . \
  --platform managed \
  --region asia-south1 \
  --allow-unauthenticated
```

## Performance Optimization

- **Batched Embeddings**: Process multiple chunks simultaneously (configurable batch size)
- **Caching**: Consider implementing Redis for frequently asked questions
- **Index Tuning**: Adjust `approximate_neighbors_count` based on dataset size
- **Asynchronous Processing**: FastAPI supports async/await for I/O operations

## Troubleshooting

### Common Issues

1. **Authentication Error**
   ```
   google.auth.exceptions.DefaultCredentialsError
   ```
   **Solution:** Run `gcloud auth application-default login`

2. **Index Deployment Takes Too Long**
   - Normal behavior: 30-40 minutes for initial deployment
   - Monitor in GCP Console: Vertex AI > Vector Search

3. **Translation Errors**
   - Ensure Cloud Translation API is enabled
   - Check quota limits in GCP Console

4. **Twilio Webhook Timeout**
   - Twilio expects response within 15 seconds
   - Consider implementing async processing with callback

## Limitations

- Translation currently supports only English and Hindi
- Vector index requires manual redeployment for new documents
- Twilio sandbox has message template restrictions

## Future Enhancements

- [ ] Support for additional Indian languages (Tamil, Telugu, Bengali, etc.)
- [ ] Voice message support
- [ ] Image-based queries (symptoms photos)
- [ ] Appointment scheduling integration
- [ ] Analytics dashboard for query insights
- [ ] Automated document updates and reindexing
- [ ] Multi-user session management
- [ ] Feedback collection mechanism

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## Citations

This project uses information from official government sources. See [CITATIONS.md](CITATIONS.md) for complete attribution.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **Ministry of Health and Family Welfare (MoHFW), India** - Primary health information source
- **Indian Council of Medical Research (ICMR)** - Medical guidelines and research
- **Google Cloud** - Vertex AI infrastructure
- **Twilio** - WhatsApp Business API
- **OpenAI** - GPT-4 language model
- **LangChain Community** - RAG framework

## Contact

For questions, issues, or contributions, please open an issue on GitHub or contact the maintainers.

---

**Disclaimer:** This chatbot is designed to provide general health information based on official sources. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult qualified healthcare providers for medical concerns.
