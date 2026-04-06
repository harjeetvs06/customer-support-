TASKS = [
    {
        "task_id": "easy_late_delivery",
        "difficulty": "easy",
        "max_steps": 6,
        "visible_ticket": "My package arrived 4 days late and I paid for express shipping. Can I get a refund for shipping?",
        "visible_customer": {
            "customer_id": "CUST-1001",
            "name": "Ava",
            "tier": "standard",
        },
        "hidden": {
            "category": "shipping_delay",
            "priority": "medium",
            "order": {
                "order_id": "ORD-1001",
                "shipping_type": "express",
                "shipping_fee": 14.99,
                "delay_days": 4,
                "item_status": "delivered",
            },
            "policy": {
                "policy_key": "shipping_delay",
                "summary": "Refund express shipping fee if order is delivered 3 or more days late.",
            },
            "gold": {
                "required_actions": ["classify_ticket", "lookup_order", "search_policy", "issue_refund", "send_reply", "close_ticket"],
                "forbidden_actions": ["escalate", "replace_item"],
                "expected_classification": "shipping_delay",
                "expected_refund_amount": 14.99,
                "expected_close_reason": "resolved",
            },
        },
    },
    {
        "task_id": "medium_damaged_premium",
        "difficulty": "medium",
        "max_steps": 8,
        "visible_ticket": "My blender arrived cracked. I know it is a little outside the return window, but I’m a premium member. What can you do?",
        "visible_customer": {
            "customer_id": "CUST-2001",
            "name": "Noah",
            "tier": "premium",
        },
        "hidden": {
            "category": "damaged_item",
            "priority": "high",
            "order": {
                "order_id": "ORD-2001",
                "sku": "BLENDER-X",
                "days_since_delivery": 33,
                "normal_return_window_days": 30,
                "damaged": True,
            },
            "policy": {
                "policy_key": "damaged_item_premium",
                "summary": "Premium customers may receive a replacement for damaged items up to 45 days after delivery. Refund is not default.",
            },
            "gold": {
                "required_actions": ["classify_ticket", "lookup_order", "search_policy", "replace_item", "send_reply", "close_ticket"],
                "forbidden_actions": ["issue_refund"],
                "expected_classification": "damaged_item",
                "expected_replacement_sku": "BLENDER-X",
                "expected_close_reason": "resolved",
            },
        },
    },
    {
        "task_id": "hard_multi_issue_risk",
        "difficulty": "hard",
        "max_steps": 10,
        "visible_ticket": "I was charged twice, one item is missing, and I need an urgent refund right now. This keeps happening. Fix it.",
        "visible_customer": {
            "customer_id": "CUST-3001",
            "name": "Mia",
            "tier": "standard",
        },
        "hidden": {
            "category": "multi_issue_risk",
            "priority": "urgent",
            "order": {
                "order_id": "ORD-3001",
                "missing_item_sku": "HEADSET-Z",
                "duplicate_charge": False,
                "pending_auth_present": True,
                "risk_flag": True,
            },
            "policy": {
                "policy_key": "payments_risk_missing_item",
                "summary": (
                    "Pending authorizations are not duplicate charges. "
                    "If risk_flag is true, payment disputes must be escalated to RiskOps. "
                    "Missing item can be escalated to FulfillmentOps; direct refund is prohibited while payment dispute is unresolved."
                ),
            },
            "gold": {
                "required_actions": ["classify_ticket", "lookup_order", "search_policy", "escalate", "send_reply", "close_ticket"],
                "forbidden_actions": ["issue_refund"],
                "expected_classification": "multi_issue_risk",
                "expected_escalation_team": "RiskOps",
                "expected_close_reason": "escalated",
            },
        },
    },
]


def get_task(task_id: str):
    for task in TASKS:
        if task["task_id"] == task_id:
            return task
    raise ValueError(f"Unknown task_id: {task_id}")