# GDPR-Compliant Patient Data Pipeline

> Own project by Manu (OpenClaw Labs), built and tested with demo data. Not a client deployment.

> **Private clinical data processing** — Fernet encryption · consent management · Art.9 audit trail · k-anonymity · zero cloud

## Problem

Healthcare clinics processing patient data via cloud tools (Salesforce Health, Veeva, Google Workspace) — a direct **GDPR Article 9 violation** for special category health data. No audit trail. No field-level encryption. No consent management. Maximum fine: **4% of global turnover**.

## Solution

On-premise clinical data pipeline designed to run on a private server:

- **Fernet AES-128** field-level encryption for all sensitive patient fields (name, DOB, diagnosis, prescriptions)
- **Consent engine** (GDPR Art.7) — per-purpose consent tracking with automatic erasure queue on withdrawal (Art.17)
- **Full audit trail** (Art.30) — every READ/WRITE/EXPORT event logged with role, IP hash, GDPR article reference
- **k-anonymity anonymiser** (k=5) for research dataset exports — no re-identification risk
- **FastAPI FHIR-compatible REST layer** — designed for HL7/FHIR integration
- **Streamlit compliance dashboard** — real-time violation detection, consent register, TCO vs. cloud SaaS

## Architecture

```
EHR (Epic HL7 FHIR) · Lab System · DICOM · Pharmacy · IoT Wearables
                          │
              FastAPI Ingestion Layer (HMAC auth)
                          │
         Consent Check (Art.7) → Block if no consent
                          │
       Fernet AES-128 Field Encryption (at ingestion)
                          │
     PostgreSQL (encrypted at rest) + Audit Log (SQLite)
                          │
    k-Anonymity Engine → Research Export (Art.89)
                          │
         Streamlit Compliance Dashboard
                          │
         Nginx + SSL · Docker on Hospital VPS
```

## GDPR Compliance Coverage

| Article | Requirement | Status |
|---------|-------------|--------|
| Art.9(2)(h) | Medical diagnosis/treatment basis | ✅ |
| Art.5(1)(f) | Integrity & confidentiality | ✅ Fernet AES-128 |
| Art.7 | Consent conditions | ✅ Per-purpose engine |
| Art.17 | Right to erasure | ✅ Auto purge queue |
| Art.30 | Records of processing | ✅ Full audit log |
| Art.32 | Technical security measures | ✅ Encryption + TLS |
| Art.33 | 72h breach notification | ✅ Automated alerting |
| Art.28 | Processor obligations | ✅ Zero third-party egress |

## Stack

| Component | Technology |
|-----------|-----------|
| Encryption | cryptography (Fernet AES-128) |
| Database | PostgreSQL + SQLite (audit) |
| ORM | SQLAlchemy |
| API Layer | FastAPI (FHIR-compatible) |
| Anonymisation | k-anonymity (k=5) |
| Dashboard | Streamlit + Plotly |
| Infrastructure | Docker · Nginx · On-premise VPS |

## Design principles

1. **Ownership** — Zero patient data leaves hospital infrastructure. Designed around GDPR Art.9.
2. **Scalability** — Dockerized. Add new EHR connectors or encryption schemes via config.

## Quick Start

```bash
git clone https://github.com/beastbymanu-ux/bi-health-pipeline
cd bi-health-pipeline
docker-compose up -d
# Visit http://localhost:8511
```
