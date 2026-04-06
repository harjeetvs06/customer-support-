from fastapi import FastAPI
from app.env import SupportOpsEnv
from app.models import Action

app = FastAPI(title="SupportOpsEnv")

env = SupportOpsEnv()


@app.get("/")
def root():
    return {"message": "SupportOpsEnv is running"}


@app.post("/reset")
def reset(task_id: str | None = None):
    obs = env.reset(task_id=task_id)
    return obs.model_dump()


@app.post("/step")
def step(action: Action):
    result = env.step(action)
    return result.model_dump()


@app.get("/state")
def state():
    return env.state()