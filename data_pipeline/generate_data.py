import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

PLANS = ["basic", "pro", "enterprise"]
COUNTRIES = ["US", "UK", "IN", "CA", "AU", "DE", "FR"]
CATEGORIES = ["billing", "technical", "general"]
STATUSES = ["open", "resolved", "escalated"]
SUBJECTS = [
    "Cannot login to my account", "Payment failed last month",
    "Need to upgrade plan", "App crashes on startup",
    "Invoice incorrect", "Question about pricing",
    "Data not syncing", "Want to cancel subscription",
    "Billing dispute", "Performance issues",
    "API rate limit exceeded", "Request for refund",
    "Missing data after migration", "Support too slow",
    "Feature request: export data",
]


def generate_customers(n: int = 1000) -> pd.DataFrame:
    now = datetime.utcnow()
    records = [{
        "id": i,
        "name": f"Customer_{i:04d}",
        "email": f"customer{i:04d}@example.com",
        "plan": random.choices(PLANS, weights=[0.5, 0.35, 0.15])[0],
        "signup_date": (now - timedelta(days=random.randint(10, 1000))).strftime("%Y-%m-%d %H:%M:%S"),
        "country": random.choice(COUNTRIES),
        "age": random.randint(22, 65),
    } for i in range(1, n + 1)]
    df = pd.DataFrame(records)
    os.makedirs("data/raw", exist_ok=True)
    df.to_csv("data/raw/customers.csv", index=False)
    print(f"Generated {len(df)} customers -> data/raw/customers.csv")
    return df


def generate_tickets(customers_df: pd.DataFrame, n: int = 3000) -> pd.DataFrame:
    records = []
    for i in range(1, n + 1):
        cid = random.randint(1, len(customers_df))
        category = random.choices(CATEGORIES, weights=[0.3, 0.5, 0.2])[0]
        status = random.choices(STATUSES, weights=[0.3, 0.55, 0.15])[0]
        created = datetime.utcnow() - timedelta(days=random.randint(1, 500))
        resolved = None
        if status == "resolved":
            resolved = (created + timedelta(days=random.randint(1, 14))).strftime("%Y-%m-%d %H:%M:%S")
        records.append({
            "id": i,
            "customer_id": cid,
            "subject": random.choice(SUBJECTS),
            "category": category,
            "status": status,
            "created_at": created.strftime("%Y-%m-%d %H:%M:%S"),
            "resolved_at": resolved,
            "sentiment_score": round(random.uniform(-1, 1), 3),
        })
    df = pd.DataFrame(records)
    df.to_csv("data/raw/tickets.csv", index=False)
    print(f"Generated {len(df)} tickets -> data/raw/tickets.csv")
    return df


if __name__ == "__main__":
    cdf = generate_customers(1000)
    generate_tickets(cdf, 3000)
