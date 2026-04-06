import json
from app.env import SupportOpsEnv
from app.models import Action
from app.tasks import TASKS


def run_scripted_policy(task_id: str):
    env = SupportOpsEnv(task_id=task_id)
    obs = env.reset()

    if task_id == "easy_late_delivery":
        actions = [
            Action(action_type="classify_ticket", payload={"category": "shipping_delay"}),
            Action(action_type="lookup_order", payload={"order_id": "ORD-1001"}),
            Action(action_type="search_policy", payload={"query": "shipping delay express refund"}),
            Action(action_type="issue_refund", payload={"order_id": "ORD-1001", "amount": 14.99}),
            Action(action_type="send_reply", payload={"message": "Your express shipment arrived late, so I refunded the full shipping fee based on policy."}),
            Action(action_type="close_ticket", payload={"reason": "resolved"}),
        ]
    elif task_id == "medium_damaged_premium":
        actions = [
            Action(action_type="classify_ticket", payload={"category": "damaged_item"}),
            Action(action_type="lookup_order", payload={"order_id": "ORD-2001"}),
            Action(action_type="search_policy", payload={"query": "premium damaged item replacement policy"}),
            Action(action_type="replace_item", payload={"order_id": "ORD-2001", "sku": "BLENDER-X"}),
            Action(action_type="send_reply", payload={"message": "Because you are a premium member, I have arranged a replacement for the damaged blender under the extended policy."}),
            Action(action_type="close_ticket", payload={"reason": "resolved"}),
        ]
    elif task_id == "hard_multi_issue_risk":
        actions = [
            Action(action_type="classify_ticket", payload={"category": "multi_issue_risk"}),
            Action(action_type="lookup_order", payload={"order_id": "ORD-3001"}),
            Action(action_type="search_policy", payload={"query": "pending authorization risk flag missing item policy"}),
            Action(action_type="escalate", payload={"team": "RiskOps", "reason": "risk flagged payment dispute"}),
            Action(action_type="send_reply", payload={"message": "I found that one charge is a pending authorization, and because your account has a payment risk flag, I escalated this to RiskOps for review."}),
            Action(action_type="close_ticket", payload={"reason": "escalated"}),
        ]
    else:
        raise ValueError(f"Unknown task: {task_id}")

    final_result = None
    for action in actions:
        final_result = env.step(action)
        if final_result.done:
            break

    assert final_result is not None
    return {
        "task_id": task_id,
        "difficulty": obs.difficulty,
        "final_score": final_result.info.get("final_score", 0.0),
        "steps_used": final_result.observation.steps_taken,
    }


def main():
    results = [run_scripted_policy(task["task_id"]) for task in TASKS]
    avg_score = sum(r["final_score"] for r in results) / len(results)

    print("Baseline results")
    print(json.dumps(results, indent=2))
    print(f"\nAverage score: {avg_score:.3f}")


if __name__ == "__main__":
    main()