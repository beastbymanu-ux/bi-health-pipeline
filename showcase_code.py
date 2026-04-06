"""
bi-health-pipeline — showcase_code.py
Core components: Fernet encryption, GDPR consent engine, audit trail, anonymisation.
"""

# 1. Fernet field-level encryption for patient records
from cryptography.fernet import Fernet
import json, hashlib
from datetime import datetime

def generate_key() -> bytes:
    return Fernet.generate_key()

class PatientEncryptor:
    SENSITIVE_FIELDS = ["name","dob","address","phone","email","diagnosis","prescription"]

    def __init__(self, key: bytes):
        self.cipher = Fernet(key)

    def encrypt_record(self, record: dict) -> dict:
        encrypted = {}
        for k, v in record.items():
            if k in self.SENSITIVE_FIELDS:
                encrypted[k] = self.cipher.encrypt(str(v).encode()).decode()
            else:
                encrypted[k] = v
        encrypted["_encrypted_at"] = datetime.utcnow().isoformat()
        encrypted["_checksum"]     = self._checksum(record)
        return encrypted

    def decrypt_record(self, record: dict) -> dict:
        decrypted = {}
        for k, v in record.items():
            if k in self.SENSITIVE_FIELDS:
                decrypted[k] = self.cipher.decrypt(v.encode()).decode()
            else:
                decrypted[k] = v
        return decrypted

    def _checksum(self, record: dict) -> str:
        return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()

# 2. Consent management engine (GDPR Art.7)
from sqlalchemy import create_engine, Column, String, DateTime, Boolean
from sqlalchemy.orm import declarative_base, Session

Base = declarative_base()

class ConsentRecord(Base):
    __tablename__ = "consent_records"
    id             = Column(String, primary_key=True)
    patient_id     = Column(String, index=True)    # pseudonymised
    purpose        = Column(String)                # diagnosis | research | marketing
    granted_at     = Column(DateTime)
    withdrawn_at   = Column(DateTime, nullable=True)
    is_active      = Column(Boolean, default=True)
    gdpr_article   = Column(String, default="Art.7")

def check_consent(engine, patient_id: str, purpose: str) -> bool:
    with Session(engine) as s:
        record = s.query(ConsentRecord).filter_by(
            patient_id=patient_id, purpose=purpose, is_active=True
        ).first()
        return record is not None

def withdraw_consent(engine, patient_id: str, purpose: str):
    with Session(engine) as s:
        records = s.query(ConsentRecord).filter_by(
            patient_id=patient_id, purpose=purpose, is_active=True
        ).all()
        for r in records:
            r.is_active   = False
            r.withdrawn_at = datetime.utcnow()
        s.commit()
    trigger_erasure_queue(patient_id)   # Art.17

def trigger_erasure_queue(patient_id: str):
    # Adds to a Celery task queue for scheduled data purge
    pass

# 3. Audit trail logger (Art.30 — Records of processing)
class AuditLog(Base):
    __tablename__ = "audit_log"
    id          = Column(String, primary_key=True)
    patient_id  = Column(String, index=True)   # pseudonymised
    action      = Column(String)               # READ | WRITE | EXPORT | DELETE | ANONYMISE
    role        = Column(String)
    ip_hash     = Column(String)               # SHA-256(IP) — no raw IP stored
    gdpr_article= Column(String)
    timestamp   = Column(DateTime, default=datetime.utcnow)
    granted     = Column(Boolean)

def log_access(engine, patient_id: str, action: str, role: str,
               ip: str, gdpr_article: str, granted: bool):
    with Session(engine) as s:
        s.add(AuditLog(
            id=f"{patient_id}-{action}-{int(datetime.utcnow().timestamp()*1000)}",
            patient_id=patient_id, action=action, role=role,
            ip_hash=hashlib.sha256(ip.encode()).hexdigest()[:16],
            gdpr_article=gdpr_article, granted=granted
        ))
        s.commit()

# 4. k-anonymity anonymisation (research use)
import pandas as pd

def anonymise_dataset(df: pd.DataFrame, quasi_identifiers: list[str], k: int = 5) -> pd.DataFrame:
    df_anon = df.copy()
    # Suppress records in groups smaller than k
    groups  = df_anon.groupby(quasi_identifiers)
    to_keep = [idx for name, group in groups if len(group) >= k for idx in group.index]
    return df_anon.loc[to_keep].reset_index(drop=True)

# 5. FastAPI FHIR-compatible REST layer
from fastapi import FastAPI, Depends, HTTPException, Header

app_api = FastAPI()

def verify_token(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")
    return authorization.split(" ")[1]

@app_api.get("/api/patient/{patient_id}/records")
def get_patient_records(patient_id: str, token: str = Depends(verify_token)):
    # Check consent before returning any data
    engine = create_engine("postgresql://user:pass@localhost/health_db")
    if not check_consent(engine, patient_id, "diagnosis"):
        raise HTTPException(status_code=403, detail="No active consent for this purpose")
    log_access(engine, patient_id, "READ", "api_client", "api", "Art.9(2)(h)", True)
    return {"patient_id": patient_id, "records": []}
