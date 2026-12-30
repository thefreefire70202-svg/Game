"""Bounded async orchestration for local virtual players."""
from __future__ import annotations
import asyncio
from dataclasses import dataclass

@dataclass
class Session:
    player_id: str
    state: str = "idle"

class Orchestrator:
    def __init__(self, concurrency: int = 10):
        if not 1 <= concurrency <= 100:
            raise ValueError("concurrency must be between 1 and 100")
        self.semaphore = asyncio.Semaphore(concurrency)
    async def run_virtual_session(self, session: Session) -> dict:
        async with self.semaphore:
            session.state = "running"
            await asyncio.sleep(0)
            session.state = "completed"
            return {"player_id": session.player_id, "state": session.state}
    async def run_many(self, count: int) -> list[dict]:
        if not 1 <= count <= 1000:
            raise ValueError("count must be between 1 and 1000")
        sessions = [Session(f"sim-{i+1:04d}") for i in range(count)]
        return await asyncio.gather(*(self.run_virtual_session(s) for s in sessions))
