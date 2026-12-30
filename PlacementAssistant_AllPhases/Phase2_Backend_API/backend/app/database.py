"""SQLite persistence via SQLAlchemy: every resume analysis is saved."""
from datetime import datetime
from pathlib import Path

from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DB_PATH = Path(__file__).resolve().parents[1] / "placement.db"   # backend/placement.db
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Analysis(Base):
    __tablename__ = "analyses"
    id = Column(Integer, primary_key=True)
    filename = Column(String(255))
    role = Column(String(100))
    ats_score = Column(Integer)
    match_percent = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(engine)


def save_analysis(filename, role, score, match) -> int:
    with SessionLocal() as db:
        row = Analysis(filename=filename, role=role, ats_score=score, match_percent=match)
        db.add(row)
        db.commit()
        return row.id


def list_analyses(limit: int = 20) -> list[dict]:
    with SessionLocal() as db:
        rows = db.query(Analysis).order_by(Analysis.id.desc()).limit(limit).all()
        return [{"id": r.id, "filename": r.filename, "role": r.role, "ats_score": r.ats_score,
                 "match_percent": r.match_percent, "created_at": r.created_at.isoformat()} for r in rows]
