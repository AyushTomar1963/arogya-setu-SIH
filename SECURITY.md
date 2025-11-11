# Security Policy

## Overview

The Arogya Sahayak project takes security seriously. This document outlines our security policies, vulnerability disclosure procedures, and best practices for maintaining a secure deployment.

**Important:** Since this project handles health information, security and privacy are of utmost importance.

## Table of Contents

- [Supported Versions](#supported-versions)
- [Reporting a Vulnerability](#reporting-a-vulnerability)
- [Security Best Practices](#security-best-practices)
- [Known Security Considerations](#known-security-considerations)
- [Data Privacy](#data-privacy)
- [Security Updates](#security-updates)

---

## Supported Versions

We provide security updates for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| main    | :white_check_mark: |
| < 1.0   | :x:                |

**Note:** As this project is in active development, we recommend always using the latest version from the `main` branch.

---

## Reporting a Vulnerability

We appreciate responsible disclosure of security vulnerabilities.

### How to Report

**DO NOT** create a public GitHub issue for security vulnerabilities.

Instead:

1. **Email**: Send details to [SECURITY_EMAIL_HERE] with subject line: `[SECURITY] Arogya Sahayak Vulnerability`

2. **Include**:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if available)
   - Your contact information

3. **PGP Encryption** (Optional):
   - PGP Key: [LINK_TO_PGP_KEY]
   - Fingerprint: [PGP_FINGERPRINT]

### What to Expect

- **Acknowledgment**: Within 48 hours
- **Initial Assessment**: Within 5 business days
- **Regular Updates**: Every 7 days until resolution
- **Fix Timeline**: Critical issues within 30 days, others within 90 days
- **Credit**: Public acknowledgment in release notes (if desired)

### Scope

**In Scope:**
- Authentication and authorization bypasses
- API key exposure or credential leaks
- SQL injection, XSS, or other injection vulnerabilities
- Remote code execution
- Data leakage or privacy violations
- Denial of Service (DoS) vulnerabilities
- Dependency vulnerabilities with active exploits

**Out of Scope:**
- Social engineering attacks
- Physical security
- Attacks requiring physical access to the server
- DDoS attacks
- Issues in third-party services (report directly to them)
- Theoretical vulnerabilities without proof of concept

---

## Security Best Practices

### For Deployment

#### 1. Credential Management

**CRITICAL - Current Code Contains Hardcoded Secrets:**

The current codebase (as of this documentation) contains hardcoded API keys in:
- `ragpipeline.py` (OpenAI API key)
- Other configuration files

**IMMEDIATE ACTION REQUIRED:**

```python
# ❌ NEVER do this:
openai.api_key = "sk-proj-..."

# ✅ Always use environment variables:
openai.api_key = os.environ.get("OPENAI_API_KEY")
```

**Best Practices:**

1. **Use Environment Variables**:
   ```bash
   export OPENAI_API_KEY=sk-...
   export GOOGLE_CLOUD_PROJECT=your-project
   ```

2. **Use Secret Management Services**:
   - Google Secret Manager
   - AWS Secrets Manager
   - HashiCorp Vault
   - Azure Key Vault

3. **Rotate Keys Regularly**:
   - OpenAI API keys: Every 90 days
   - GCP service accounts: Every 180 days
   - Twilio tokens: When team members leave

4. **Principle of Least Privilege**:
   - Create service accounts with minimal permissions
   - Use separate keys for dev/staging/production

#### 2. API Security

```python
# Implement rate limiting
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/webhook")
@limiter.limit("10/minute")  # 10 requests per minute per IP
def webhook(...):
    pass
```

#### 3. Input Validation

```python
# Validate and sanitize all user inputs
from pydantic import BaseModel, validator

class Query(BaseModel):
    text: str

    @validator('text')
    def validate_text(cls, v):
        if len(v) > 1000:
            raise ValueError('Query too long')
        return v.strip()
```

#### 4. HTTPS Enforcement

```python
# Redirect HTTP to HTTPS in production
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

if os.getenv("ENVIRONMENT") == "production":
    app.add_middleware(HTTPSRedirectMiddleware)
```

#### 5. CORS Configuration

```python
# Restrict CORS origins in production
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Not "*" in production
    allow_credentials=True,
    allow_methods=["POST"],  # Only needed methods
    allow_headers=["*"],
)
```

#### 6. Logging and Monitoring

```python
# Log security events, but NEVER log sensitive data
import logging

logging.info(f"Query received from {user_id}")  # ✅
logging.info(f"API Key: {api_key}")  # ❌ NEVER
```

### For Development

1. **Never Commit Secrets**:
   ```bash
   # Use git-secrets to prevent accidental commits
   git secrets --install
   git secrets --register-aws
   git secrets --register-gcp
   ```

2. **Use `.env` Files Properly**:
   - Keep `.env` in `.gitignore`
   - Use `.env.example` for documentation
   - Set file permissions: `chmod 600 .env`

3. **Dependency Security**:
   ```bash
   # Regularly audit dependencies
   pip audit
   safety check
   ```

4. **Code Review**:
   - All code changes require review
   - Use automated security scanning (e.g., Bandit, Snyk)

---

## Known Security Considerations

### 1. API Key Exposure Risk

**Current Risk**: API keys are hardcoded in source files

**Mitigation**:
- Remove hardcoded keys before deployment
- Use environment variables or secret management
- Implement key rotation

### 2. User Data Privacy

**Consideration**: WhatsApp messages may contain sensitive health information

**Mitigation**:
- Do not log message content
- Implement data retention policies
- Encrypt data at rest and in transit
- Comply with GDPR, HIPAA, and Indian data protection laws

### 3. Injection Attacks

**Risk**: User input is processed by LLMs and database queries

**Mitigation**:
- Sanitize all user inputs
- Use parameterized queries
- Implement prompt injection protection
- Set maximum input lengths

### 4. Model Abuse

**Risk**: Users may attempt to manipulate the LLM for unintended purposes

**Mitigation**:
- Implement system prompts that enforce boundaries
- Rate limiting per user
- Content filtering for inappropriate queries
- Monitor usage patterns

### 5. Dependency Vulnerabilities

**Risk**: Third-party packages may have security vulnerabilities

**Mitigation**:
- Regular dependency updates
- Use Dependabot or Renovate
- Pin specific versions in production
- Monitor security advisories

---

## Data Privacy

### Data Handling Principles

1. **Minimize Data Collection**:
   - Collect only necessary information
   - Do not store user messages unless required for debugging

2. **Data Retention**:
   - Delete conversation logs after 30 days (configurable)
   - Anonymize analytics data
   - Provide user data deletion on request

3. **Encryption**:
   - TLS 1.3 for all network communication
   - Encrypt sensitive data at rest
   - Use Google Cloud encryption by default

4. **Compliance**:
   - **GDPR**: For European users
   - **Digital Personal Data Protection Act, 2023**: For Indian users
   - **HIPAA**: If deployed in healthcare settings (requires additional measures)

### User Rights

Users have the right to:
- Know what data is collected
- Request data deletion
- Opt-out of data processing
- Receive data in portable format

---

## Security Updates

### Monitoring

We monitor:
- GitHub Security Advisories
- CVE databases
- Dependency scanning tools
- Security mailing lists for:
  - Python security announcements
  - FastAPI security updates
  - Google Cloud security bulletins
  - OpenAI security notices

### Update Process

1. **Critical Vulnerabilities** (CVSS 9.0+):
   - Emergency patch within 24 hours
   - Immediate notification to users

2. **High Vulnerabilities** (CVSS 7.0-8.9):
   - Patch within 7 days
   - Notification in release notes

3. **Medium/Low Vulnerabilities** (CVSS < 7.0):
   - Patch in next scheduled release
   - Listed in changelog

### Staying Updated

To receive security notifications:

1. **Watch this repository** on GitHub
2. **Subscribe to releases**: Enable notifications for new releases
3. **Follow our security advisories**: GitHub Security tab
4. **Join our mailing list**: [MAILING_LIST_LINK]

---

## Security Checklist for Deployment

Before deploying to production, ensure:

- [ ] All API keys moved to environment variables
- [ ] Secrets stored in secret management service
- [ ] HTTPS enforced for all endpoints
- [ ] Rate limiting implemented
- [ ] CORS properly configured
- [ ] Input validation in place
- [ ] Security headers configured
- [ ] Logging excludes sensitive data
- [ ] Dependencies updated and audited
- [ ] Firewall rules configured
- [ ] Backup and disaster recovery plan
- [ ] Incident response plan documented
- [ ] Data retention policy implemented
- [ ] Privacy policy published
- [ ] Terms of service published

---

## Security Tools and Resources

### Recommended Tools

1. **Secret Scanning**:
   - [git-secrets](https://github.com/awslabs/git-secrets)
   - [gitleaks](https://github.com/gitleaks/gitleaks)
   - [truffleHog](https://github.com/trufflesecurity/trufflehog)

2. **Dependency Scanning**:
   - [safety](https://github.com/pyupio/safety)
   - [pip-audit](https://github.com/pypa/pip-audit)
   - [Dependabot](https://github.com/dependabot)

3. **Code Analysis**:
   - [Bandit](https://github.com/PyCQA/bandit) (Python security linter)
   - [Semgrep](https://semgrep.dev/)
   - [SonarQube](https://www.sonarqube.org/)

4. **Runtime Security**:
   - Google Cloud Security Command Center
   - AWS GuardDuty (if using AWS)
   - Datadog Security Monitoring

### External Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [Google Cloud Security Best Practices](https://cloud.google.com/security/best-practices)

---

## Contact

For security-related inquiries:

- **Email**: [SECURITY_EMAIL_HERE]
- **PGP Key**: [LINK_TO_PGP_KEY]
- **Response Time**: Within 48 hours

For general questions, use GitHub Issues (not for vulnerabilities).

---

## Acknowledgments

We appreciate the security research community's efforts in keeping this project secure. Researchers who responsibly disclose vulnerabilities will be acknowledged in our:

- Security advisories
- Release notes
- Hall of Fame (coming soon)

Thank you for helping keep Arogya Sahayak secure!

---

**Last Updated**: 2025-01-15
**Version**: 1.0
