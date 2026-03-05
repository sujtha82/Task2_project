import pandas as pd
from datetime import datetime
import os


def engineer_features(
    customers_path: str = "data/processed/customers_clean.csv",
    tickets_path: str = "data/processed/tickets_clean.csv",
) -> pd.DataFrame:
    customers = pd.read_csv(customers_path, parse_dates=["signup_date"])
    tickets = pd.read_csv(tickets_path, parse_dates=["created_at"])
    now = datetime.utcnow()

    customers["days_since_signup"] = (now - customers["signup_date"]).dt.days

    agg = tickets.groupby("customer_id").agg(
        ticket_count=("id", "count"),
        avg_sentiment=("sentiment_score", "mean"),
        open_tickets=("status", lambda x: (x == "open").sum()),
        escalated_tickets=("status", lambda x: (x == "escalated").sum()),
        billing_issues=("category", lambda x: (x == "billing").sum()),
    ).reset_index()

    features = customers[["id", "days_since_signup"]].merge(
        agg, left_on="id", right_on="customer_id", how="left"
    ).drop(columns=["customer_id"]).fillna({
        "ticket_count": 0, "avg_sentiment": 0.0,
        "open_tickets": 0, "escalated_tickets": 0, "billing_issues": 0,
    }).rename(columns={"id": "customer_id"})

    os.makedirs("data/processed", exist_ok=True)
    features.to_csv("data/processed/features.csv", index=False)
    print(f"Features engineered: {len(features)} rows -> data/processed/features.csv")
    return features


if __name__ == "__main__":
    engineer_features()
