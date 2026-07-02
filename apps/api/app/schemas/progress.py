from typing import Literal

from pydantic import BaseModel

StageName = Literal["extracting", "reconstructing", "optimizing", "generating_markdown"]
StageStatus = Literal["pending", "running", "done", "error"]


class StageEvent(BaseModel):
    stage: StageName
    status: StageStatus
    percent: int
    message: str | None = None
