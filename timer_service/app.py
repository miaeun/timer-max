from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, StringConstraints

from . import storage


class TimerRequest(BaseModel):
    duration_minutes: Annotated[int, Field(gt=0, strict=True)]
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class TimerResponse(BaseModel):
    id: int
    due_at: datetime


def create_app(db_path: Path = storage.DATABASE_PATH) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        storage.initialize_database(db_path)
        yield

    app = FastAPI(title="Timer service", lifespan=lifespan)

    @app.post("/timers", status_code=status.HTTP_201_CREATED)
    def create_timer(timer: TimerRequest) -> TimerResponse:
        try:
            due_at = datetime.now(UTC) + timedelta(minutes=timer.duration_minutes)
        except OverflowError as error:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Timer duration is too long.",
            ) from error

        timer_id = storage.save_timer(due_at, timer.message, db_path=db_path)
        return TimerResponse(id=timer_id, due_at=due_at)

    return app


app = create_app()
