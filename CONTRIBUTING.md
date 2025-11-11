# Contributing to Arogya Sahayak

Thank you for your interest in contributing to Arogya Sahayak! This project aims to make verified health information accessible to everyone, and we welcome contributions from the community.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Contribution Guidelines](#contribution-guidelines)
- [Style Guidelines](#style-guidelines)
- [Commit Message Guidelines](#commit-message-guidelines)
- [Pull Request Process](#pull-request-process)
- [Adding Health Data Sources](#adding-health-data-sources)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors, regardless of background, identity, or experience level.

### Expected Behavior

- Be respectful and considerate
- Use welcoming and inclusive language
- Accept constructive criticism gracefully
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment, discrimination, or offensive comments
- Trolling or insulting/derogatory comments
- Public or private harassment
- Publishing others' private information without permission
- Other conduct that could reasonably be considered inappropriate

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates.

**When submitting a bug report, include:**

- Clear, descriptive title
- Steps to reproduce the issue
- Expected behavior vs actual behavior
- Screenshots or error messages (if applicable)
- Environment details:
  - Python version
  - OS and version
  - Relevant package versions

**Bug Report Template:**

```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce:
1. Set up '...'
2. Run command '...'
3. Observe error '...'

**Expected behavior**
What you expected to happen.

**Environment:**
- OS: [e.g., Windows 11, Ubuntu 22.04]
- Python Version: [e.g., 3.10.5]
- Package Version: [e.g., fastapi==0.104.0]

**Additional context**
Any other relevant information.
```

### Suggesting Enhancements

Enhancement suggestions are welcome! Please provide:

- Clear, descriptive title
- Detailed description of the proposed feature
- Explanation of why this enhancement would be useful
- Possible implementation approach (optional)

### Adding Language Support

We welcome translations! To add support for a new language:

1. Check if Google Cloud Translation API supports the language
2. Update `translator.py` with new language methods
3. Add example queries in the README
4. Test thoroughly with native speakers

### Improving Documentation

Documentation improvements are highly valued:

- Fix typos or clarify unclear sections
- Add examples or use cases
- Improve API documentation
- Translate documentation to other languages

### Code Contributions

See the [Development Setup](#development-setup) section below.

## Development Setup

### Prerequisites

- Python 3.10 or higher
- Git
- Google Cloud Project with Vertex AI enabled
- Twilio account (for WhatsApp testing)
- OpenAI API key

### Setup Steps

1. **Fork the repository** on GitHub

2. **Clone your fork**
```bash
git clone https://github.com/YOUR_USERNAME/arogya-sahayak.git
cd arogya-sahayak
```

3. **Add upstream remote**
```bash
git remote add upstream https://github.com/ORIGINAL_OWNER/arogya-sahayak.git
```

4. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

5. **Install dependencies**
```bash
pip install -r requirements.txt
```

6. **Set up environment variables**

Create `.env` file (see README.md for required variables)

7. **Create a feature branch**
```bash
git checkout -b feature/your-feature-name
```

## Contribution Guidelines

### Before Starting Work

1. Check existing issues and pull requests
2. For major changes, open an issue first to discuss
3. Get approval from maintainers before starting significant work

### While Working

1. Write clear, documented code
2. Follow the project's code style
3. Add tests for new features
4. Update documentation as needed
5. Keep commits focused and atomic

### Code Quality Standards

- **Functionality**: Code must work as intended
- **Readability**: Use clear variable names and add comments for complex logic
- **Maintainability**: Follow DRY principles, avoid code duplication
- **Testing**: Add tests for new functionality
- **Documentation**: Update docstrings and README as needed

## Style Guidelines

### Python Code Style

Follow [PEP 8](https://peps.python.org/pep-0008/) guidelines:

```python
# Good
def get_rag_response(query: str) -> str:
    """
    Generate RAG response for user query.

    Args:
        query: User's health-related question

    Returns:
        AI-generated response based on retrieved context
    """
    retrieved_context = retrieve_context(query)
    return generate_response(context, query)

# Avoid
def getRagResponse(q):
    c = retrieve_context(q)
    return generate_response(c,q)
```

### Naming Conventions

- **Functions/Methods**: `snake_case`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private methods**: `_leading_underscore`

### Comments and Docstrings

- Use docstrings for all functions, classes, and modules
- Format: Google style or NumPy style
- Explain *why*, not just *what*

```python
def retrieve_context(query_text: str) -> str:
    """
    Retrieve relevant context using hybrid vector search.

    Combines dense embeddings (Vertex AI) with sparse embeddings (TF-IDF)
    to find the most relevant health information chunks for the query.

    Args:
        query_text: The user's query in natural language

    Returns:
        Concatenated text from the top 3 most relevant chunks

    Raises:
        Exception: If vector search endpoint is unavailable
    """
    # Implementation
```

### Import Organization

```python
# Standard library imports
import os
import json
from datetime import datetime

# Third-party imports
from fastapi import FastAPI, Form
from google.cloud import aiplatform

# Local imports
from translator import TranslationService
```

## Commit Message Guidelines

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```
feat(translation): add Tamil language support

- Add Tamil translation methods to TranslationService
- Update language detection to handle Tamil script
- Add Tamil test cases

Closes #42
```

```
fix(rag): handle empty context retrieval gracefully

Previously crashed when no relevant chunks were found.
Now returns a user-friendly error message.

Fixes #38
```

## Pull Request Process

### Before Submitting

1. **Update your branch** with latest upstream changes:
```bash
git fetch upstream
git rebase upstream/main
```

2. **Test your changes**:
```bash
# Run tests
python -m pytest

# Test manually
python ragpipeline.py
uvicorn app:app --reload
```

3. **Check code quality**:
```bash
# Format code
black .

# Check linting
flake8 .
```

4. **Update documentation** if needed

### Submitting Pull Request

1. Push your branch to your fork:
```bash
git push origin feature/your-feature-name
```

2. Open pull request on GitHub

3. Fill out the PR template completely:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Refactoring

## Testing
How was this tested?

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-reviewed the code
- [ ] Commented complex code sections
- [ ] Updated documentation
- [ ] Added tests for new functionality
- [ ] All tests pass locally
- [ ] No merge conflicts with main branch

## Related Issues
Closes #issue_number
```

4. Wait for review from maintainers

5. Address review feedback if requested

6. Once approved, maintainers will merge your PR

### After Merge

1. Delete your feature branch:
```bash
git branch -d feature/your-feature-name
git push origin --delete feature/your-feature-name
```

2. Update your local main branch:
```bash
git checkout main
git pull upstream main
```

## Adding Health Data Sources

When contributing health data sources:

### Source Requirements

- **Official**: Must be from government or recognized medical institutions
- **Verified**: Information must be fact-checked and current
- **Cited**: Include proper attribution and source URLs
- **Language**: Original documents can be in English or Hindi

### Process

1. Add PDF to `rag_sources/` directory

2. Update `CITATIONS.md` with source details:
```markdown
### [Document Title]
- **Source**: Ministry of Health and Family Welfare, India
- **URL**: https://example.gov.in/document.pdf
- **Date Accessed**: 2025-01-15
- **Description**: Brief description of content
- **License**: Public Domain / CC BY 4.0 / etc.
```

3. Rerun data ingestion:
```bash
python data_ingest.py
```

4. Test with relevant queries

5. Submit PR with:
   - New PDF file
   - Updated CITATIONS.md
   - Test results

### Medical Information Guidelines

- Focus on **prevention and awareness**, not diagnosis
- Include disclaimers for consulting healthcare professionals
- Avoid outdated medical information
- Cross-reference with multiple official sources when possible

## Questions or Need Help?

- Open an issue with the `question` label
- Reach out to maintainers
- Join our community discussions

## Recognition

All contributors will be acknowledged in the project. Significant contributions may be highlighted in release notes.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Arogya Sahayak and helping make health information accessible to all!
