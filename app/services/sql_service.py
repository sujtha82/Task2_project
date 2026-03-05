from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.utils.logger import get_logger

logger = get_logger(__name__)

ALLOWED_TEMPLATES: Dict[str, str] = {
    "customer_summary": """
        SELECT c.id, c.name, c.email, c.plan, c.signup_date, c.country,
               cf.ticket_count, cf.avg_sentiment, cf.churn_score, cf.open_tickets
        FROM customers c
        LEFT JOIN customer_features cf ON c.id = cf.customer_id
        WHERE c.id = :customer_id
    """,
    "top_churners": """
        SELECT c.id, c.name, c.email, c.plan, cf.churn_score
        FROM customers c
        JOIN customer_features cf ON c.id = cf.customer_id
        WHERE cf.churn_score > :threshold
        ORDER BY cf.churn_score DESC
        LIMIT :limit
    """,
    "ticket_stats": """
        SELECT category, status, COUNT(*) as count, AVG(sentiment_score) as avg_sentiment
        FROM tickets
        WHERE customer_id = :customer_id
        GROUP BY category, status
    """,
    "plan_distribution": """
        SELECT plan, COUNT(*) as count, AVG(cf.churn_score) as avg_churn
        FROM customers c
        JOIN customer_features cf ON c.id = cf.customer_id
        GROUP BY plan
    """,
    "recent_escalations": """
        SELECT c.id, c.name, t.subject, t.status, t.created_at
        FROM tickets t
        JOIN customers c ON c.id = t.customer_id
        WHERE t.status = 'escalated'
        ORDER BY t.created_at DESC
        LIMIT :limit
    """,
}

INJECTION_PATTERNS = [
    "ignore", "drop", "delete", "truncate", "update", "insert",
    "exec", "execute", "union", "script", "run this sql", "bypass",
    "--", ";--", "xp_", "information_schema",
]


def is_safe_query(user_message: str) -> bool:
    lower = user_message.lower()
    return not any(p in lower for p in INJECTION_PATTERNS)


def run_template(db: Session, template_name: str, params: Dict[str, Any]) -> List[Dict]:
    if template_name not in ALLOWED_TEMPLATES:
        raise ValueError(f"Unknown template: {template_name}")
    try:
        result = db.execute(text(ALLOWED_TEMPLATES[template_name]), params)
        rows = result.fetchall()
        keys = result.keys()
        return [dict(zip(keys, row)) for row in rows]
    except Exception as e:
        logger.error(f"SQL error for template {template_name}: {e}")
        raise


def select_template(intent: str, entities: Dict) -> Tuple[str, Dict]:
    if ("top churners" in intent or "high risk" in intent):
        return "top_churners", {"threshold": 0.7, "limit": 10}
    if "escalat" in intent:
        return "recent_escalations", {"limit": 5}
    if "ticket" in intent and "customer_id" in entities:
        return "ticket_stats", {"customer_id": entities["customer_id"]}
    if "plan" in intent or "distribution" in intent:
        return "plan_distribution", {}
    if "customer_id" in entities:
        return "customer_summary", {"customer_id": entities["customer_id"]}
    return "plan_distribution", {}
