import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import (
    create_engine, Column, String, Boolean,
    Float, Integer, Text, DateTime, func
)
from sqlalchemy.orm import declarative_base, sessionmaker

# ── Connection string ─────────────────────────────────────────────────────────
# Production  → set DATABASE_URL env var (PostgreSQL from Supabase / Render / Railway)
# Local dev   → falls back to SQLite file in project root
SQLITE_FALLBACK_URL = "sqlite:///./smartfarming.db"
DATABASE_URL = os.environ.get("DATABASE_URL", SQLITE_FALLBACK_URL)

# Render / Railway give postgres:// or postgresql:// — SQLAlchemy 2.0 defaults to psycopg (v3).
# Explicitly use postgresql+psycopg2:// to use psycopg2-binary reliably.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
elif DATABASE_URL.startswith("postgresql://") and not DATABASE_URL.startswith("postgresql+"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

def _build_engine(url: str):
    if "sqlite" in url:
        return create_engine(url, connect_args={"check_same_thread": False})
    return create_engine(url, connect_args={"connect_timeout": 3}, pool_pre_ping=True)

engine = _build_engine(DATABASE_URL)

# Verify remote PostgreSQL is actually reachable; otherwise transparently fall back to local SQLite
if "sqlite" not in DATABASE_URL:
    db_host = DATABASE_URL.split("@")[-1].split("/")[0] if "@" in DATABASE_URL else "PostgreSQL"
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql("SELECT 1")
        print(f"[Database] Active backend: Neon Cloud PostgreSQL ({db_host})")
    except Exception as e:
        print(f"[Database] PostgreSQL ({db_host}) unreachable ({e}). Falling back to Local SQLite.")
        DATABASE_URL = SQLITE_FALLBACK_URL
        engine = _build_engine(DATABASE_URL)
else:
    print("[Database] Active backend: Local SQLite")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ── ORM Models ────────────────────────────────────────────────────────────────

class Contribution(Base):
    """Community-submitted labeled image for model retraining."""
    __tablename__ = "contributions"

    id               = Column(String(36),  primary_key=True, default=lambda: str(uuid.uuid4()))
    image_url        = Column(Text,         nullable=False)   # Public URL (Supabase / local)
    storage_path     = Column(Text)                           # Internal storage path / key
    label            = Column(String(200),  nullable=False)   # Disease class label
    crop_type        = Column(String(100))                    # Optional crop hint
    contributor_name = Column(String(200))                    # Optional
    contributor_email= Column(String(200))                    # Optional
    verified         = Column(Boolean,      default=False)    # Admin-approved label
    used_in_training = Column(Boolean,      default=False)    # Already included in a run
    notes            = Column(Text)                           # Admin notes
    submitted_at     = Column(DateTime,     default=datetime.utcnow)


class ModelVersion(Base):
    """Tracks every model training run and its performance metrics."""
    __tablename__ = "model_versions"

    id                  = Column(Integer,      primary_key=True, autoincrement=True)
    version             = Column(String(50),   nullable=False)   # e.g. "v1.0", "v2.1"
    accuracy            = Column(Float)                           # Val accuracy %
    val_loss            = Column(Float)
    trained_on_samples  = Column(Integer)                         # Total training images used
    new_contributions   = Column(Integer)                         # Community images in this run
    hf_repo             = Column(String(200))                     # HuggingFace repo  (optional)
    weights_filename    = Column(String(200))                     # "best_model.pth"
    is_active           = Column(Boolean,      default=False)     # Currently deployed
    notes               = Column(Text)
    created_at          = Column(DateTime,     default=datetime.utcnow)


# ── Helpers ───────────────────────────────────────────────────────────────────

def init_db():
    """Create all tables (safe to call on every startup)."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency — yields a scoped DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
