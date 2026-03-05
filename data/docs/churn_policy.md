# Churn Risk Policy
doc_link: file://data/docs/churn_policy.md
source: churn_policy.md

## Overview
This document defines the churn risk policy and escalation procedures.

## Risk Score Definitions

| Risk Level | Score Range | Response SLA |
|------------|-------------|--------------|
| Low        | 0.0 – 0.39  | 7 days       |
| Medium     | 0.40 – 0.69 | 72 hours     |
| High       | 0.70 – 1.0  | 24 hours     |

## Churn Signal Weights

The deterministic churn model uses the following weighted heuristics:

- **High ticket volume** (>5 tickets): +0.05 per excess ticket
- **Negative avg sentiment** (<-0.3): contributes up to +0.30 churn risk
- **Open unresolved tickets**: +0.15 per open ticket
- **Escalated tickets**: +0.25 per escalation
- **Billing disputes**: +0.20 per billing incident
- **Customer tenure**: -0.001 per day (loyalty offset)

## Escalation Procedures

1. System flags customer with churn_score > 0.70
2. Automated alert sent to Customer Success team
3. CSM assigned within 2 hours
4. Personalized outreach within 24 hours
5. Retention offer prepared based on plan and history
6. 7-day follow-up to confirm satisfaction
7. Case closed when churn_score drops below 0.40

## Data Privacy
All churn predictions are stored internally and never shared externally without
customer consent. Confidence scores and model factors are logged for auditability.
