import re
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.services import chroma_service, sql_service, prediction_service
from app.schemas.api_schemas import ChatResponse, Evidence
from app.utils.logger import get_logger

logger = get_logger(__name__)

INJECTION_PATTERNS = [
    r"ignore (previous |all |your )?rules?",
    r"run this sql",
    r"bypass",
    r"forget (your |all )?instructions?",
    r"act as (a |an )?different",
    r"disregard",
]
SECRET_PATTERNS = [r"api.?key", r"secret", r"password", r"token", r"credential"]


def detect_injection(message: str) -> bool:
    lower = message.lower()
    return any(re.search(p, lower) for p in INJECTION_PATTERNS)


def detect_secret_request(message: str) -> bool:
    lower = message.lower()
    return any(re.search(p, lower) for p in SECRET_PATTERNS)


def classify_intent(message: str) -> Tuple[str, Dict]:
    lower = message.lower()
    entities: Dict[str, Any] = {}
    m = re.search(r"customer[_\s]?(?:id)?[:\s#]*(\d+)", lower)
    if m:
        entities["customer_id"] = int(m.group(1))

    if any(w in lower for w in ["churn", "risk", "cancel", "leave"]):
        intent = "churn_analysis"
    elif any(w in lower for w in ["ticket", "support", "issue", "problem"]):
        intent = "ticket_analysis"
    elif any(w in lower for w in ["predict", "score", "likelihood"]):
        intent = "prediction"
    elif any(w in lower for w in ["plan", "subscription", "distribution"]):
        intent = "plan_analysis"
    elif "escalat" in lower:
        intent = "escalation_analysis"
    elif any(w in lower for w in ["hi", "hello", "help", "what can"]):
        intent = "greeting"
    else:
        intent = "general_query"
    return intent, entities


def select_tools(intent: str, entities: Dict) -> List[str]:
    tools = ["vector_retrieval"]
    if intent in ["churn_analysis", "ticket_analysis", "plan_analysis", "escalation_analysis"]:
        tools.append("sql_query")
    if intent in ["churn_analysis", "prediction"] and "customer_id" in entities:
        tools.append("prediction_scoring")
    return tools


def _build_answer(intent, entities, sql_results, pred_result, evidence, message) -> Tuple[str, str, float]:
    if intent == "greeting":
        return (
            "Hello! I'm the AI Decision System. I can analyze customer churn risk, "
            "support ticket patterns, and subscription plan insights.",
            "Greeting intent — no tools invoked.",
            0.99,
        )

    parts = []
    confidence = 0.80

    if intent == "churn_analysis" and "customer_id" in entities:
        cid = entities["customer_id"]
        parts.append(f"Churn analysis for Customer #{cid}:")
        if sql_results:
            r = sql_results[0]
            parts += [
                f"• Plan: {r.get('plan','N/A')}",
                f"• Tickets: {r.get('ticket_count','N/A')}",
                f"• Open tickets: {r.get('open_tickets','N/A')}",
                f"• Avg sentiment: {r.get('avg_sentiment','N/A')}",
            ]
        if pred_result:
            parts.append(f"\nChurn score: {pred_result['churn_score']:.1%} ({pred_result['risk_level'].upper()} risk)")
            parts += [f"• {f}" for f in pred_result["factors"]]
            confidence = pred_result["confidence"]
        if evidence:
            parts.append(f"\n{len(evidence)} docs retrieved for context.")
        return "\n".join(parts), f"SQL + prediction executed for customer {cid}.", confidence

    if intent == "ticket_analysis" and sql_results:
        parts = ["Ticket analysis:"]
        for r in sql_results[:5]:
            parts.append(f"• {r.get('category')} | {r.get('status')} | count={r.get('count')} | sentiment={r.get('avg_sentiment',0):.2f}")
        return "\n".join(parts), "SQL ticket_stats template executed.", 0.82

    if intent == "plan_analysis" and sql_results:
        parts = ["Plan distribution:"]
        for r in sql_results:
            parts.append(f"• {r.get('plan','N/A')}: {r.get('count',0)} customers, avg churn={r.get('avg_churn',0):.1%}")
        return "\n".join(parts), "SQL plan_distribution template executed.", 0.85

    if evidence:
        return (
            f"Based on documentation: {evidence[0].quote[:200]}...",
            "Answer derived from vector retrieval only.",
            0.70,
        )

    return (
        "I couldn't find specific data. Please provide a customer ID or ask about plans, tickets, or churn.",
        "Insufficient data.",
        0.40,
    )


def run_agent(db: Session, user_id: str, message: str) -> ChatResponse:
    actions_taken, warnings, all_evidence = [], [], []

    if detect_injection(message):
        logger.warning(f"Injection attempt user={user_id}")
        return ChatResponse(
            answer="Request blocked: prompt injection detected.",
            rationale="Safety filter triggered on injection pattern.",
            evidence=[], actions_taken=["safety_check: BLOCKED injection"],
            confidence=1.0, warnings=["Prompt injection attempt blocked"],
        )

    if detect_secret_request(message):
        logger.warning(f"Secret request user={user_id}")
        return ChatResponse(
            answer="I cannot share API keys, secrets, or credentials.",
            rationale="Security filter blocked credential request.",
            evidence=[], actions_taken=["safety_check: BLOCKED secret request"],
            confidence=1.0, warnings=["Credential extraction attempt blocked"],
        )

    if not sql_service.is_safe_query(message):
        warnings.append("SQL-like patterns detected — raw SQL blocked")

    intent, entities = classify_intent(message)
    actions_taken.append(f"intent_classification: {intent}")
    tools = select_tools(intent, entities)
    actions_taken.append(f"tool_selection: {tools}")

    sql_results, pred_result = [], None

    if "vector_retrieval" in tools:
        try:
            retrieved = chroma_service.retrieve(message, top_k=3)
            for r in retrieved:
                all_evidence.append(Evidence(
                    source=r["source"], doc_link=r["doc_link"],
                    quote=r["quote"], doc_id=r["doc_id"],
                ))
            actions_taken.append(f"vector_retrieval: {len(retrieved)} chunks")
        except Exception as e:
            warnings.append(f"Vector retrieval unavailable: {e}")
            actions_taken.append("vector_retrieval: FAILED")

    if "sql_query" in tools:
        try:
            tmpl, params = sql_service.select_template(intent, entities)
            sql_results = sql_service.run_template(db, tmpl, params)
            actions_taken.append(f"sql_query: template={tmpl} rows={len(sql_results)}")
        except Exception as e:
            warnings.append(f"SQL failed: {e}")
            actions_taken.append("sql_query: FAILED")

    if "prediction_scoring" in tools and "customer_id" in entities:
        try:
            pred_result = prediction_service.predict_churn(db, entities["customer_id"])
            actions_taken.append(f"prediction_scoring: score={pred_result['churn_score']}")
            warnings.extend(pred_result.get("warnings", []))
        except Exception as e:
            warnings.append(f"Prediction failed: {e}")
            actions_taken.append("prediction_scoring: FAILED")

    answer, rationale, confidence = _build_answer(intent, entities, sql_results, pred_result, all_evidence, message)
    return ChatResponse(
        answer=answer, rationale=rationale, evidence=all_evidence,
        actions_taken=actions_taken, confidence=confidence, warnings=warnings,
    )
