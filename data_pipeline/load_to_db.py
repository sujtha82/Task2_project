import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.config import settings


def load_data():
    engine = create_engine(settings.DATABASE_URL)

    print("Loading customers...")
    customers = pd.read_csv("data/processed/customers_clean.csv", parse_dates=["signup_date"])
    customers.to_sql("customers", engine, if_exists="append", index=False, method="multi", chunksize=500)
    print(f"  Loaded {len(customers)} customers")

    print("Loading tickets...")
    tickets = pd.read_csv("data/processed/tickets_clean.csv", parse_dates=["created_at", "resolved_at"])
    tickets.to_sql("tickets", engine, if_exists="append", index=False, method="multi", chunksize=500)
    print(f"  Loaded {len(tickets)} tickets")

    print("Loading features...")
    features = pd.read_csv("data/processed/features.csv")
    features["churn_score"] = 0.0
    features["updated_at"] = datetime.utcnow()
    features.to_sql("customer_features", engine, if_exists="append", index=False, method="multi", chunksize=500)
    print(f"  Loaded {len(features)} feature rows")

    print("Data loading complete!")


if __name__ == "__main__":
    load_data()
