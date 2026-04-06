from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


ActionType = Literal[
    "classify_ticket",
    "lookup_order",
    "search_policy",
    "issue_refund",
    "replace_item",
    "escalate",
    "send_reply",
    "close_ticket",
]


class Action(BaseModel):
    action_type: ActionType
    payload: Dict[str, Any] = Field(default_factory=dict)


class Observation(BaseModel):
    task_id: str
    difficulty: str
    visible_ticket: str
    visible_customer: Dict[str, Any]
    tool_results: List[Dict[str, Any]] = Field(default_factory=list)
    steps_taken: int
    steps_remaining: int
    available_actions: List[str]
    done: bool = False


class Reward(BaseModel):
    value: float
    reason: str
    partial_scores: Dict[str, float] = Field(default_factory=dict)


class StepResult(BaseModel):
    observation: Observation
    reward: Reward
    done: bool
    info: Dict[str, Any] = Field(default_factory=dict)


class EnvState(BaseModel):
    task_id: str
    difficulty: str
    hidden: Dict[str, Any]
    visible_ticket: str
    visible_customer: Dict[str, Any]
    tool_results: List[Dict[str, Any]]
    trajectory: List[Dict[str, Any]]
    done: bool
    steps_taken: int
    max_steps: int
    final_score: float = 0.0