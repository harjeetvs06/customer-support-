from typing import Dict, List


def _action_names(trajectory: List[Dict]) -> List[str]:
    return [step["action"]["action_type"] for step in trajectory]


def grade_trajectory(task: Dict, trajectory: List[Dict], final_state: Dict) -> float:
    gold = task["hidden"]["gold"]
    order = task["hidden"]["order"]

    score = 0.0
    actions = _action_names(trajectory)

    # 1. classification
    for step in trajectory:
        if step["action"]["action_type"] == "classify_ticket":
            predicted = step["action"]["payload"].get("category")
            if predicted == gold["expected_classification"]:
                score += 0.20
            break

    # 2. lookup and policy search
    if "lookup_order" in actions:
        score += 0.15
    if "search_policy" in actions:
        score += 0.15

    # 3. task-specific resolution
    if task["task_id"] == "easy_late_delivery":
        for step in trajectory:
            if step["action"]["action_type"] == "issue_refund":
                amount = float(step["action"]["payload"].get("amount", 0.0))
                if abs(amount - gold["expected_refund_amount"]) < 1e-6:
                    score += 0.30
                break

    elif task["task_id"] == "medium_damaged_premium":
        for step in trajectory:
            if step["action"]["action_type"] == "replace_item":
                sku = step["action"]["payload"].get("sku")
                if sku == gold["expected_replacement_sku"]:
                    score += 0.30
                break

    elif task["task_id"] == "hard_multi_issue_risk":
        for step in trajectory:
            if step["action"]["action_type"] == "escalate":
                team = step["action"]["payload"].get("team")
                if team == gold["expected_escalation_team"]:
                    score += 0.30
                break

    # 4. reply quality
    for step in trajectory:
        if step["action"]["action_type"] == "send_reply":
            message = step["action"]["payload"].get("message", "").lower()
            if len(message) >= 20:
                score += 0.10
            break

    # 5. close ticket correctly
    for step in trajectory:
        if step["action"]["action_type"] == "close_ticket":
            reason = step["action"]["payload"].get("reason")
            if reason == gold["expected_close_reason"]:
                score += 0.10
            break

    # penalties
    for forbidden in gold.get("forbidden_actions", []):
        if forbidden in actions:
            score -= 0.20

    # efficiency penalty
    max_steps = task["max_steps"]
    used_steps = final_state["steps_taken"]
    if used_steps > max_steps:
        score -= 0.10
    else:
        extra = max(0, used_steps - 5)
        score -= 0.02 * extra

    # keep within [0,1]
    return max(0.0, min(1.0, score))