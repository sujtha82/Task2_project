"""Initial schema: customers, tickets, customer_features

Revision ID: 001
Revises:
Create Date: 2026-03-04
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer(), primary_key=True, index=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("plan", sa.String(50), nullable=False),
        sa.Column("signup_date", sa.DateTime(), nullable=True),
        sa.Column("country", sa.String(100), nullable=True),
        sa.Column("age", sa.Integer(), nullable=True),
    )
    op.create_table(
        "tickets",
        sa.Column("id", sa.Integer(), primary_key=True, index=True),
        sa.Column("customer_id", sa.Integer(), sa.ForeignKey("customers.id"), nullable=False),
        sa.Column("subject", sa.String(500), nullable=True),
        sa.Column("category", sa.String(100), nullable=True),
        sa.Column("status", sa.String(50), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(), nullable=True),
        sa.Column("sentiment_score", sa.Float(), nullable=True),
    )
    op.create_table(
        "customer_features",
        sa.Column("id", sa.Integer(), primary_key=True, index=True),
        sa.Column("customer_id", sa.Integer(), sa.ForeignKey("customers.id"), nullable=False, unique=True),
        sa.Column("ticket_count", sa.Integer(), default=0),
        sa.Column("avg_sentiment", sa.Float(), default=0.0),
        sa.Column("days_since_signup", sa.Integer(), default=0),
        sa.Column("open_tickets", sa.Integer(), default=0),
        sa.Column("escalated_tickets", sa.Integer(), default=0),
        sa.Column("billing_issues", sa.Integer(), default=0),
        sa.Column("churn_score", sa.Float(), default=0.0),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )


def downgrade():
    op.drop_table("customer_features")
    op.drop_table("tickets")
    op.drop_table("customers")
