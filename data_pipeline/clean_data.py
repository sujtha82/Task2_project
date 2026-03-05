import pandas as pd
import os


def clean_customers(path: str = "data/raw/customers.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    before = len(df)
    df = df.drop_duplicates(subset=["email"]).dropna(subset=["name", "email", "plan"])
    df["plan"] = df["plan"].str.lower().str.strip()
    df = df[df["plan"].isin({"basic", "pro", "enterprise"})]
    df["age"] = df["age"].clip(18, 100)
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")
    df = df.dropna(subset=["signup_date"])
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/customers_clean.csv", index=False)
    print(f"Cleaned customers: {before} -> {len(df)} rows")
    return df


def clean_tickets(path: str = "data/raw/tickets.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.dropna(subset=["customer_id", "category", "status"])
    df["category"] = df["category"].str.lower().str.strip()
    df["status"] = df["status"].str.lower().str.strip()
    df["sentiment_score"] = df["sentiment_score"].clip(-1, 1).fillna(0.0)
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["resolved_at"] = pd.to_datetime(df["resolved_at"], errors="coerce")
    df = df.dropna(subset=["created_at"])
    df.to_csv("data/processed/tickets_clean.csv", index=False)
    print(f"Cleaned tickets: {len(df)} rows")
    return df


if __name__ == "__main__":
    clean_customers()
    clean_tickets()
