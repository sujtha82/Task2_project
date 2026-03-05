from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.models.orm_models import CustomerFeature, Customer
from app.utils.logger import get_logger

logger = get_logger(__name__)

CHURN_WEIGHTS = {
    "ticket_count": 0.05,
    "avg_sentiment": -0.30,
    "open_tickets": 0.15,
    "escalated_tickets": 0.25,
    "billing_issues": 0.20,
    "days_since_signup": -0.001,
}


def compute_churn_score(feat: CustomerFeature) -> Tuple[float, List[str], float]:
    score = 0.0
    factors = []
    confidence = 0.85

    if feat.ticket_count > 5:
        c = CHURN_WEIGHTS["ticket_count"] * (feat.ticket_count - 5)
        score += c
        factors.append(f"High ticket volume ({feat.ticket_count} tickets, +{c:.2f})")

    if feat.avg_sentiment < -0.3:
        c = CHURN_WEIGHTS["avg_sentiment"] * feat.avg_sentiment
        score += c
        factors.append(f"Negative avg sentiment ({feat.avg_sentiment:.2f}, +{abs(c):.2f})")

    if feat.open_tickets > 0:
        c = CHURN_WEIGHTS["open_tickets"] * feat.open_tickets
        score += c
        factors.append(f"Open tickets ({feat.open_tickets}, +{c:.2f})")

    if feat.escalated_tickets > 0:
        c = CHURN_WEIGHTS["escalated_tickets"] * feat.escalated_tickets
        score += c
        factors.append(f"Escalated tickets ({feat.escalated_tickets}, +{c:.2f})")
        confidence = min(confidence + 0.05, 0.95)

    if feat.billing_issues > 0:
        c = CHURN_WEIGHTS["billing_issues"] * feat.billing_issues
        score += c
        factors.append(f"Billing issues ({feat.billing_issues}, +{c:.2f})")

    tenure = CHURN_WEIGHTS["days_since_signup"] * feat.days_since_signup
    score += tenure
    if feat.days_since_signup > 365:
        factors.append(f"Long-term customer ({feat.days_since_signup} days, {tenure:.2f} offset)")

    score = max(0.0, min(1.0, score))
    if not factors:
        factors.append("No significant churn signals detected")
        confidence = 0.75
    return score, factors, confidence


def get_risk_level(score: float) -> str:
    if score >= 0.7:
        return "high"
    elif score >= 0.4:
        return "medium"
    return "low"


def predict_churn(db: Session, customer_id: int) -> Dict[str, Any]:
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise ValueError(f"Customer {customer_id} not found")

    feat = db.query(CustomerFeature).filter(CustomerFeature.customer_id == customer_id).first()
    if not feat:
        return {
            "customer_id": customer_id,
            "churn_score": 0.1,
            "risk_level": "low",
            "confidence": 0.5,
            "factors": ["No feature data available"],
            "warnings": ["Feature engineering pipeline may not have run"],
            "evidence": [],
        }

    score, factors, confidence = compute_churn_score(feat)
    risk = get_risk_level(score)
    warnings = []
    if score > 0.8:
        warnings.append("CRITICAL: Customer at very high churn risk — immediate action recommended")
    if feat.open_tickets > 3:
        warnings.append(f"Customer has {feat.open_tickets} open tickets requiring resolution")

    feat.churn_score = score
    db.commit()
    logger.info(f"Churn prediction customer={customer_id} score={score:.3f} risk={risk}")

    return {
        "customer_id": customer_id,
        "churn_score": round(score, 3),
        "risk_level": risk,
        "confidence": confidence,
        "factors": factors,
        "warnings": warnings,
        "evidence": [],
    }
