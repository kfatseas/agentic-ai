"""Traces router for observability."""

from uuid import UUID

from fastapi import APIRouter, HTTPException

from core.logging import get_logger
from core.storage import AgentEvent, AgentRun, get_db_session
from sqlmodel import select

router = APIRouter()
logger = get_logger(__name__)


@router.get("")
async def list_runs(limit: int = 50):
    """List agent runs."""
    with get_db_session() as session:
        statement = select(AgentRun).order_by(AgentRun.started_at.desc()).limit(limit)
        runs = session.exec(statement).all()

        return [
            {
                "id": run.id,
                "graph_name": run.graph_name,
                "status": run.status.value,
                "started_at": run.started_at.isoformat(),
                "ended_at": run.ended_at.isoformat() if run.ended_at else None,
            }
            for run in runs
        ]


@router.get("/{run_id}")
async def get_run(run_id: UUID):
    """Get agent run details with events."""
    with get_db_session() as session:
        run = session.get(AgentRun, run_id)

        if not run:
            raise HTTPException(status_code=404, detail="Run not found")

        # Get events
        statement = (
            select(AgentEvent)
            .where(AgentEvent.run_id == run_id)
            .order_by(AgentEvent.ts)
        )
        events = session.exec(statement).all()

        return {
            "id": run.id,
            "graph_name": run.graph_name,
            "status": run.status.value,
            "input": run.input_json,
            "output": run.output_json,
            "started_at": run.started_at.isoformat(),
            "ended_at": run.ended_at.isoformat() if run.ended_at else None,
            "error_message": run.error_message,
            "events": [
                {
                    "id": event.id,
                    "ts": event.ts.isoformat(),
                    "type": event.type.value,
                    "content": event.content_json,
                }
                for event in events
            ],
        }
