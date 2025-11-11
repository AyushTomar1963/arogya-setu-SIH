# Citations and Attributions

This document provides proper attribution for all data sources, APIs, frameworks, and other resources used in the Arogya Sahayak project.

## Table of Contents

- [Health Data Sources](#health-data-sources)
- [AI and Machine Learning](#ai-and-machine-learning)
- [Cloud Infrastructure](#cloud-infrastructure)
- [Communication APIs](#communication-apis)
- [Frameworks and Libraries](#frameworks-and-libraries)
- [Research Papers and Methodologies](#research-papers-and-methodologies)

---

## Health Data Sources

All health information provided by Arogya Sahayak is derived from official government sources and verified medical institutions.

### Ministry of Health and Family Welfare (MoHFW), India

- **Organization**: Ministry of Health and Family Welfare, Government of India
- **Website**: https://www.mohfw.gov.in/
- **Content Used**: Public health guidelines, disease prevention information, vaccination schedules
- **License**: Government of India Open Data License / Public Domain
- **Date Accessed**: 2025-01-15
- **Attribution**: Content is based on information from the Ministry of Health and Family Welfare, Government of India.

**Key Resources:**
- National Health Programs
- Disease surveillance bulletins
- Vaccination guidelines
- Public health advisories

### Indian Council of Medical Research (ICMR)

- **Organization**: Indian Council of Medical Research
- **Website**: https://www.icmr.gov.in/
- **Content Used**: Medical research findings, disease management protocols, clinical guidelines
- **License**: Public Domain / Open Access
- **Date Accessed**: 2025-01-15
- **Attribution**: Information derived from research and guidelines published by the Indian Council of Medical Research.

**Key Resources:**
- Clinical practice guidelines
- Disease epidemiology reports
- Public health research publications

### National Centre for Disease Control (NCDC)

- **Organization**: National Centre for Disease Control, India
- **Website**: https://ncdc.gov.in/
- **Content Used**: Disease outbreak information, prevention strategies
- **License**: Public Domain
- **Date Accessed**: 2025-01-15

### World Health Organization (WHO) - India

- **Organization**: World Health Organization - Regional Office for South-East Asia
- **Website**: https://www.who.int/india
- **Content Used**: Global health standards adapted for Indian context
- **License**: CC BY-NC-SA 3.0 IGO
- **Date Accessed**: 2025-01-15

---

## AI and Machine Learning

### OpenAI GPT-4

- **Provider**: OpenAI
- **Model**: GPT-4
- **Purpose**: Natural language generation for health information responses
- **API Documentation**: https://platform.openai.com/docs/
- **Terms of Service**: https://openai.com/policies/terms-of-use
- **Citation**:
  ```
  OpenAI. (2023). GPT-4 Technical Report. arXiv:2303.08774.
  ```

### Google Cloud Vertex AI

#### Text Embeddings API

- **Provider**: Google Cloud
- **Model**: text-embedding-004
- **Purpose**: Dense vector embeddings for semantic search
- **Documentation**: https://cloud.google.com/vertex-ai/docs/generative-ai/embeddings/get-text-embeddings
- **License**: Google Cloud Terms of Service

#### Vertex AI Matching Engine

- **Provider**: Google Cloud
- **Purpose**: Vector similarity search for RAG retrieval
- **Documentation**: https://cloud.google.com/vertex-ai/docs/matching-engine/overview
- **License**: Google Cloud Terms of Service

### Scikit-learn TF-IDF Vectorizer

- **Library**: scikit-learn
- **Version**: 1.3+
- **Purpose**: Sparse embeddings for hybrid search
- **License**: BSD 3-Clause License
- **Citation**:
  ```
  Pedregosa et al. (2011). Scikit-learn: Machine Learning in Python.
  Journal of Machine Learning Research, 12, 2825-2830.
  ```
- **URL**: https://scikit-learn.org/

---

## Cloud Infrastructure

### Google Cloud Platform

- **Provider**: Google LLC
- **Services Used**:
  - Cloud Storage (document storage)
  - Cloud Translation API (multilingual support)
  - Vertex AI (embeddings and vector search)
  - Cloud Run (optional deployment)
- **Documentation**: https://cloud.google.com/docs
- **Terms of Service**: https://cloud.google.com/terms

---

## Communication APIs

### Twilio WhatsApp Business API

- **Provider**: Twilio Inc.
- **API**: WhatsApp Business API
- **Purpose**: WhatsApp message handling and delivery
- **Documentation**: https://www.twilio.com/docs/whatsapp
- **Terms of Service**: https://www.twilio.com/legal/tos
- **Privacy Policy**: https://www.twilio.com/legal/privacy

### WhatsApp

- **Provider**: Meta Platforms, Inc.
- **Platform**: WhatsApp Messenger
- **Purpose**: End-user messaging interface
- **Terms of Service**: https://www.whatsapp.com/legal/terms-of-service
- **Business Policy**: https://www.whatsapp.com/legal/business-policy

---

## Frameworks and Libraries

### FastAPI

- **Framework**: FastAPI
- **Author**: Sebastián Ramírez (@tiangolo)
- **Purpose**: Web framework for API endpoints
- **License**: MIT License
- **URL**: https://fastapi.tiangolo.com/
- **Citation**:
  ```
  Ramírez, S. (2018). FastAPI. https://github.com/tiangolo/fastapi
  ```

### LangChain

- **Framework**: LangChain
- **Purpose**: RAG pipeline orchestration and LLM chaining
- **License**: MIT License
- **URL**: https://www.langchain.com/
- **GitHub**: https://github.com/langchain-ai/langchain
- **Citation**:
  ```
  Chase, H. (2022). LangChain. https://github.com/langchain-ai/langchain
  ```

### Uvicorn

- **Library**: Uvicorn
- **Purpose**: ASGI server for FastAPI
- **License**: BSD 3-Clause License
- **URL**: https://www.uvicorn.org/

### PyPDF / pypdf

- **Library**: pypdf
- **Purpose**: PDF document parsing and text extraction
- **License**: BSD 3-Clause License
- **GitHub**: https://github.com/py-pdf/pypdf

### Python

- **Language**: Python
- **Version**: 3.10+
- **License**: Python Software Foundation License
- **URL**: https://www.python.org/

---

## Research Papers and Methodologies

### Retrieval-Augmented Generation (RAG)

**Primary Paper:**
```
Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., ... & Kiela, D. (2020).
Retrieval-augmented generation for knowledge-intensive nlp tasks.
Advances in Neural Information Processing Systems, 33, 9459-9474.
```

**URL**: https://arxiv.org/abs/2005.11401

### Hybrid Search (Dense + Sparse Embeddings)

**Relevant Papers:**

1. **Dense-Sparse Hybrid Retrieval**:
   ```
   Zamani, H., Dehghani, M., Croft, W. B., Learned-Miller, E., & Kamps, J. (2018).
   From neural re-ranking to neural ranking: Learning a sparse representation for inverted indexing.
   In Proceedings of the 27th ACM International Conference on Information and Knowledge Management (pp. 497-506).
   ```

2. **Vector Search**:
   ```
   Johnson, J., Douze, M., & Jégou, H. (2019).
   Billion-scale similarity search with GPUs.
   IEEE Transactions on Big Data, 7(3), 535-547.
   ```

### TF-IDF (Term Frequency-Inverse Document Frequency)

**Original Papers:**

1. Salton, G., & Buckley, C. (1988). Term-weighting approaches in automatic text retrieval. Information Processing & Management, 24(5), 513-523.

2. Sparck Jones, K. (1972). A statistical interpretation of term specificity and its application in retrieval. Journal of Documentation, 28(1), 11-21.

---

## Data Processing and Chunking

### Recursive Character Text Splitter

- **Source**: LangChain library
- **Method**: Recursive character-based text splitting with overlap
- **Parameters Used**:
  - Chunk size: 1000 characters
  - Chunk overlap: 100 characters
- **Purpose**: Semantic preservation during document segmentation

---

## Translation and Localization

### Google Cloud Translation API

- **Provider**: Google Cloud
- **API**: Cloud Translation API v2
- **Languages Supported**: English (en), Hindi (hi)
- **Documentation**: https://cloud.google.com/translate/docs
- **License**: Google Cloud Terms of Service

---

## Additional Acknowledgments

### Open Source Community

This project builds upon the work of countless open source contributors. Special thanks to:

- The Python Software Foundation
- FastAPI and Starlette maintainers
- LangChain community
- scikit-learn contributors
- Google Cloud AI team
- Twilio developer community

### Testing and Validation

- Health information verified against official MoHFW and ICMR publications
- Translation accuracy validated by bilingual medical professionals (where applicable)
- System testing performed with synthetic health queries

---

## Data Versioning

- **Health Data Last Updated**: 2025-01-15
- **Vector Index Version**: hybrid_index_v1
- **Model Versions**:
  - GPT-4: Latest stable (as of 2025-01)
  - text-embedding-004: Google Vertex AI
  - TF-IDF: scikit-learn 1.3+

---

## Disclaimer

While this project uses official government sources and verified medical information:

1. **Not Medical Advice**: Information provided is for educational purposes only and should not be considered medical advice
2. **Consult Professionals**: Always consult qualified healthcare providers for medical concerns
3. **Information Currency**: Health guidelines may change; always verify with current official sources
4. **Translation Accuracy**: Automated translations may not capture all nuances; refer to original documents when in doubt

---

## How to Cite This Project

If you use or reference this project in research or publications, please cite as:

```bibtex
@software{arogya_sahayak_2025,
  title = {Arogya Sahayak: AI-Powered Public Health Assistant},
  author = {[Contributors]},
  year = {2025},
  url = {https://github.com/yourusername/arogya-sahayak},
  note = {WhatsApp chatbot providing verified health information from Indian government sources}
}
```

---

## Updates and Corrections

If you notice any missing attributions, incorrect citations, or outdated information:

1. Open an issue on GitHub
2. Provide the correct attribution details
3. Submit a pull request with the correction

We are committed to properly acknowledging all sources and contributors.

---

## License Compatibility

All cited works and dependencies are compatible with the MIT License used by this project. Commercial use, modification, and distribution are permitted under the terms specified in the [LICENSE](LICENSE) file.

---

**Last Updated**: 2025-01-15
**Maintained By**: Arogya Sahayak Contributors
