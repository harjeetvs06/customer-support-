# SupportOps Env

SupportOps Env is a real-world RL-style environment for customer support ticket triage and resolution.

## Why this environment
This environment simulates a realistic support workflow:
- classify support issue
- inspect order details
- search internal policy
- choose correct resolution
- reply to customer
- close or escalate ticket

## Tasks
1. easy_late_delivery  
   Refund express shipping fee for a late delivery.

2. medium_damaged_premium  
   Replace a damaged product for a premium customer under an exception policy.

3. hard_multi_issue_risk  
   Handle a risk-sensitive payment dispute plus missing-item complaint.

## Action space
Structured actions:
- classify_ticket
- lookup_order
- search_policy
- issue_refund
- replace_item
- escalate
- send_reply
- close_ticket

## Observation space
Each observation includes:
- task_id
- difficulty
- visible ticket text
- visible customer info
- tool results
- steps taken
- steps remaining
- available actions
- done flag

## Reward design
Dense reward shaping:
- correct classification: positive reward
- order/policy retrieval: positive reward
- correct resolution: large positive reward
- helpful reply: positive reward
- wrong or unsafe actions: penalty
- small per-step penalty

## Grading
Each task is scored from 0.0 to 1.0 using deterministic rules:
- classification correctness
- correct information retrieval
- policy-compliant resolution
- response completeness
- closing/escalation correctness
- efficiency penalties

## Local setup

```bash
python -m venv .venv