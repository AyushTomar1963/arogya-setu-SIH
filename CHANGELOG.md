# Changelog

All notable changes to the Arogya Sahayak project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned Features
- [ ] Support for additional Indian languages (Tamil, Telugu, Bengali, Marathi)
- [ ] Voice message support via WhatsApp
- [ ] Image-based symptom queries
- [ ] Automated document reindexing pipeline
- [ ] Analytics dashboard for query insights
- [ ] Caching layer for frequently asked questions
- [ ] Admin panel for content management
- [ ] A/B testing framework for response optimization

---

## [0.1.0] - 2025-01-15

### Added (Initial Release)

#### Core Features
- RAG (Retrieval-Augmented Generation) pipeline with hybrid search
- WhatsApp integration via Twilio API
- Bilingual support (English and Hindi) with automatic translation
- Vertex AI Matching Engine for vector search
- FastAPI webhook endpoint for message handling
- Welcome message system for first-time users

#### AI/ML Components
- Dense embeddings using Vertex AI `text-embedding-004`
- Sparse embeddings using TF-IDF vectorization
- Hybrid search with configurable RRF (Reciprocal Rank Fusion)
- OpenAI GPT-4 integration for response generation
- Google Cloud Translation API for Hindi ↔ English translation

#### Data Processing
- PDF document ingestion pipeline
- Recursive character text splitter (1000 chars, 100 overlap)
- Batch embedding generation (5 chunks per batch)
- ID-to-text mapping for efficient chunk retrieval
- Google Cloud Storage integration for document storage

#### Documentation
- Comprehensive README.md with architecture diagrams
- CONTRIBUTING.md with development guidelines
- CITATIONS.md with proper source attributions
- SECURITY.md with security policies
- CODE_OF_CONDUCT.md for community guidelines
- LICENSE (MIT License with health information disclaimer)
- .env.example for configuration reference
- CHANGELOG.md for version tracking

#### Configuration
- Environment-based configuration support
- Cross-platform Google Cloud credential detection
- Configurable RAG parameters (neighbors, alpha, temperature)
- Modular translation service

#### Developer Tools
- Comprehensive .gitignore for Python/GCP projects
- Test functions for pipeline validation
- Jupyter notebooks for data exploration
- Docker support (Dockerfile included)

### Known Issues

⚠️ **CRITICAL SECURITY ISSUES** (Must be fixed before production):
- API keys hardcoded in source files (ragpipeline.py)
- Credentials exposed in version control history
- No rate limiting implemented
- No input validation on webhook endpoint
- Missing HTTPS enforcement
- CORS not configured restrictively

### Technical Debt
- Translation service initialization could be more robust
- No automated testing suite
- No CI/CD pipeline configured
- Vector index requires manual redeployment for new documents
- Session management not implemented
- No query logging or analytics

### Dependencies

#### Python Packages
- fastapi - Web framework for API endpoints
- uvicorn - ASGI server
- twilio - WhatsApp Business API client
- google-cloud-aiplatform - Vertex AI integration
- google-cloud-storage - Cloud Storage client
- google-cloud-translate - Translation API client
- langchain - RAG orchestration framework
- langchain-google-vertexai - Vertex AI integration for LangChain
- pypdf - PDF parsing
- scikit-learn - TF-IDF vectorization
- python-dotenv - Environment variable management

#### Cloud Services
- Google Cloud Vertex AI (text-embedding-004, Matching Engine)
- Google Cloud Storage
- Google Cloud Translation API
- OpenAI API (GPT-4)
- Twilio WhatsApp Business API

### Performance
- Average response time: ~2-3 seconds per query
- Vector search retrieval: Top 3 chunks in ~500ms
- Translation overhead: ~300-500ms per request
- Embedding generation: ~200ms per query

### Limitations
- English and Hindi only (no other languages)
- Maximum query length: Unlimited (needs to be restricted)
- No caching (each query hits all services)
- Synchronous processing (blocks during LLM generation)
- No conversation history or context retention
- Twilio sandbox restrictions apply

---

## Version History

### [0.1.0] - 2025-01-15
- Initial release with core RAG functionality
- WhatsApp integration via Twilio
- Bilingual support (English/Hindi)
- Basic documentation and security policies

---

## Upgrade Guide

### From Development to 0.1.0

This is the first tagged release. If you were using code from the repository before:

1. **Update environment variables**:
   - Copy `.env.example` to `.env`
   - Fill in all required credentials
   - Remove hardcoded API keys from code

2. **Update dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Reindex data** (if using old embeddings):
   ```bash
   python data_ingest.py
   ```

4. **Update Twilio webhook URL** to point to new deployment

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this changelog.

### How to Update This Changelog

When making changes:

1. Add entries under `[Unreleased]` section
2. Categorize changes:
   - **Added** - New features
   - **Changed** - Changes to existing functionality
   - **Deprecated** - Soon-to-be removed features
   - **Removed** - Now removed features
   - **Fixed** - Bug fixes
   - **Security** - Security vulnerability fixes

3. On release, move unreleased items to new version section with date

### Example Entry Format

```markdown
### Added
- New feature X that does Y (#123)

### Fixed
- Bug where Z would crash when W (#456)

### Security
- Fix for XSS vulnerability in endpoint A (#789)
```

---

## Support

- **Issues**: Report bugs or request features on [GitHub Issues](https://github.com/yourusername/arogya-sahayak/issues)
- **Discussions**: Ask questions in [GitHub Discussions](https://github.com/yourusername/arogya-sahayak/discussions)
- **Security**: Report vulnerabilities per [SECURITY.md](SECURITY.md)

---

## Links

- [Homepage](https://github.com/yourusername/arogya-sahayak)
- [Documentation](README.md)
- [Releases](https://github.com/yourusername/arogya-sahayak/releases)

---

**Format**: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
**Versioning**: [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
