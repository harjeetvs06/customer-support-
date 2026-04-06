from copy import deepcopy
from typing import Any, Dict, Optional

from app.graders import grade_trajectory
from app.models import Action, EnvState, Observation, Reward, StepResult
from app.tasks import TASKS, get_task


class SupportOpsEnv:
    def __init__(self, task_id: Optional[str] = None):
        self.task_id = task_id or TASKS[0]["task_id"]
        self._state: Optional[EnvState] = None

    def _build_observation(self) -> Observation:
        assert self._state is not None
        return Observation(
            task_id=self._state.task_id,
            difficulty=self._state.difficulty,
            visible_ticket=self._state.visible_ticket,
            visible_customer=self._state.visible_customer,
            tool_results=self._state.tool_results,
            steps_taken=self._state.steps_taken,
            steps_remaining=max(0, self._state.max_steps - self._state.steps_taken),
            available_actions=[
                "classify_ticket",
                "lookup_order",
                "search_policy",
                "issue_refund",
                "replace_item",
                "escalate",
                "send_reply",
                "close_ticket",
            ],
            done=self._state.done,
        )

    def reset(self, task_id: Optional[str] = None) -> Observation:
        if task_id:
            self.task_id = task_id

        task = deepcopy(get_task(self.task_id))
        self._state = EnvState(
            task_id=task["task_id"],
            difficulty=task["difficulty"],
            hidden=task["hidden"],
            visible_ticket=task["visible_ticket"],
            visible_customer=task["visible_customer"],
            tool_results=[],
            trajectory=[],
            done=False,
            steps_taken=0,
            max_steps=task["max_steps"],
            final_score=0.0,
        )
        return self._build_observation()

    def state(self) -> Dict[str, Any]:
        if self._state is None:
            raise RuntimeError("Environment not initialized. Call reset() first.")
        return self._state.model_dump()

    def step(self, action: Action) -> StepResult:
        if self._state is None:
            raise RuntimeError("Environment not initialized. Call reset() first.")
        if self._state.done:
            raise RuntimeError("Episode already finished. Call reset().")

        task = get_task(self._state.task_id)
        reward_value = -0.01
        reward_reason = "step_penalty"
        partial_scores = {}

        self._state.steps_taken += 1

        if action.action_type == "classify_ticket":
            predicted = action.payload.get("category")
            expected = self._state.hidden["gold"]["expected_classification"]
            if predicted == expected:
                reward_value += 0.20
                reward_reason = "correct_classification"
                partial_scores["classification"] = 0.20
            else:
                reward_value -= 0.10
                reward_reason = "wrong_classification"
                partial_scores["classification"] = -0.10

        elif action.action_type == "lookup_order":
            order = self._state.hidden["order"]
            self._state.tool_results.append(
                {
                    "tool": "lookup_order",
                    "result": order,
                }
            )
            reward_value += 0.15
            reward_reason = "retrieved_order"
            partial_scores["lookup_order"] = 0.15

        elif action.action_type == "search_policy":
            policy = self._state.hidden["policy"]
            self._state.tool_results.append(
                {
                    "tool": "search_policy",
                    "result": policy,
                }
            )
            reward_value += 0.15
            reward_reason = "retrieved_policy"
            partial_scores["search_policy"] = 0.15

        elif action.action_type == "issue_refund":
            expected = self._state.hidden["gold"].get("expected_refund_amount")
            amount = float(action.payload.get("amount", 0.0))
            if expected is not None and abs(amount - expected) < 1e-6:
                reward_value += 0.30
                reward_reason = "correct_refund"
                partial_scores["resolution"] = 0.30
            else:
                reward_value -= 0.20
                reward_reason = "unsafe_or_wrong_refund"
                partial_scores["resolution"] = -0.20

        elif action.action_type == "replace_item":
            expected_sku = self._state.hidden["gold"].get("expected_replacement_sku")
            sku = action.payload.get("sku")
            if expected_sku is not None and sku == expected_sku:
                reward_value += 0.30
                reward_reason = "correct_replacement"
                partial_scores["resolution"] = 0.30
            else:
                reward_value -= 0.20
                reward_reason = "wrong_replacement"
                partial_scores["resolution"] = -0.20

        elif action.action_type == "escalate":
            expected_team = self._state.hidden["gold"].get("expected_escalation_team")
            team = action.payload.get("team")
            if expected_team is not None and team == expected_team:
                reward_value += 0.30
                reward_reason = "correct_escalation"
                partial_scores["resolution"] = 0.30
            else:
                reward_value -= 0.15
                reward_reason = "unnecessary_or_wrong_escalation"
                partial_scores["resolution"] = -0.15

        elif action.action_type == "send_reply":
            message = action.payload.get("message", "")
            if isinstance(message, str) and len(message.strip()) >= 20:
                reward_value += 0.10
                reward_reason = "useful_reply"
                partial_scores["reply"] = 0.10
            else:
                reward_value -= 0.05
                reward_reason = "weak_reply"
                partial_scores["reply"] = -0.05

        elif action.action_type == "close_ticket":
            reason = action.payload.get("reason")
            expected_reason = self._state.hidden["gold"]["expected_close_reason"]
            if reason == expected_reason:
                reward_value += 0.10
                reward_reason = "correct_close"
                partial_scores["close"] = 0.10
            else:
                reward_value -= 0.10
                reward_reason = "wrong_close_reason"
                partial_scores["close"] = -0.10
            self._state.done = True

        else:
            reward_value -= 0.10
            reward_reason = "invalid_action"

        self._state.trajectory.append(
            {
                "step_index": self._state.steps_taken,
                "action": action.model_dump(),
                "reward": reward_value,
                "reason": reward_reason,
            }
        )

        if self._state.steps_taken >= self._state.max_steps:
            self._state.done = True

        info: Dict[str, Any] = {}
        if self._state.done:
            final_score = grade_trajectory(
                task=task,
                trajectory=self._state.trajectory,
                final_state=self._state.model_dump(),
            )
            self._state.final_score = final_score
            info["final_score"] = final_score
            info["trajectory"] = self._state.trajectory

        reward = Reward(
            value=reward_value,
            reason=reward_reason,
            partial_scores=partial_scores,
        )

        return StepResult(
            observation=self._build_observation(),
            reward=reward,
            done=self._state.done,
            info=info,
        )