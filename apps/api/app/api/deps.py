from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.config import Settings, get_settings
from app.services.jobs import JobStore

SettingsDep = Annotated[Settings, Depends(get_settings)]


@lru_cache
def get_job_store() -> JobStore:
    return JobStore()


JobStoreDep = Annotated[JobStore, Depends(get_job_store)]
