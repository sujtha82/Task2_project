from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    plan = Column(String(50), nullable=False)
    signup_date = Column(DateTime, default=datetime.utcnow)
    country = Column(String(100))
    age = Column(Integer)
    tickets = relationship("Ticket", back_populates="customer")
    features = relationship("CustomerFeature", back_populates="customer", uselist=False)


class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    subject = Column(String(500))
    category = Column(String(100))
    status = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    sentiment_score = Column(Float, nullable=True)
    customer = relationship("Customer", back_populates="tickets")


class CustomerFeature(Base):
    __tablename__ = "customer_features"
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), unique=True, nullable=False)
    ticket_count = Column(Integer, default=0)
    avg_sentiment = Column(Float, default=0.0)
    days_since_signup = Column(Integer, default=0)
    open_tickets = Column(Integer, default=0)
    escalated_tickets = Column(Integer, default=0)
    billing_issues = Column(Integer, default=0)
    churn_score = Column(Float, default=0.0)
    updated_at = Column(DateTime, default=datetime.utcnow)
    customer = relationship("Customer", back_populates="features")
