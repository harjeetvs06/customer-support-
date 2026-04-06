from app.env import SupportOpsEnv
from app.models import Action


def test_reset_works():
    env = SupportOpsEnv()
    obs = env.reset()
    assert obs.task_id == "easy_late_delivery"
    assert obs.steps_taken == 0
    assert obs.done is False


def test_step_works():
    env = SupportOpsEnv("easy_late_delivery")
    env.reset()
    result = env.step(Action(action_type="classify_ticket", payload={"category": "shipping_delay"}))
    assert result.reward.value > 0
    assert result.done is False


def test_full_episode():
    env = SupportOpsEnv("easy_late_delivery")
    env.reset()

    env.step(Action(action_type="classify_ticket", payload={"category": "shipping_delay"}))
    env.step(Action(action_type="lookup_order", payload={"order_id": "ORD-1001"}))
    env.step(Action(action_type="search_policy", payload={"query": "refund policy"}))
    env.step(Action(action_type="issue_refund", payload={"order_id": "ORD-1001", "amount": 14.99}))
    env.step(Action(action_type="send_reply", payload={"message": "Refund processed for the late express shipping fee."}))
    result = env.step(Action(action_type="close_ticket", payload={"reason": "resolved"}))

    assert result.done is True
    assert 0.0 <= result.info["final_score"] <= 1.0