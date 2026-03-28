"""
BOA-Tracker Database
SQLAlchemy models and database utilities
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Numeric
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()


class Transaction(Base):
    """Transaction model for storing Plaid transactions"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    plaid_id = Column(String, unique=True, nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    description = Column(String)
    merchant_name = Column(String, index=True)
    amount = Column(Numeric(10, 2), nullable=False)  # Positive = expense, negative = income
    category = Column(String, index=True)
    section = Column(String)
    is_recurring = Column(Boolean, default=False)
    imported_at = Column(DateTime, default=datetime.utcnow)


class MerchantCache(Base):
    """Merchant cache for storing categorized merchants"""
    __tablename__ = "merchants_cache"

    raw_name = Column(String, primary_key=True)
    clean_name = Column(String)
    category = Column(String)
    last_seen = Column(DateTime, default=datetime.utcnow)


class Budget(Base):
    """Budget model for tracking monthly spending"""
    __tablename__ = "budgets"

    month = Column(String, primary_key=True)  # Format: YYYY-MM
    total_spent = Column(Numeric(10, 2), default=0)
    food_spent = Column(Numeric(10, 2), default=0)
    income = Column(Numeric(10, 2), default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)


# Database engine and session will be initialized in Phase 1
engine = None
SessionLocal = None


def init_db(database_url: str):
    """Initialize database engine and session"""
    global engine, SessionLocal
    engine = create_engine(database_url, echo=False)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    if SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
