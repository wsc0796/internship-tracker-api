from typing import Protocol

from sqlalchemy.orm import Session

from src.models.agent_call_log import AgentCallLog


class AgentCallLogRepository(Protocol):
    def create(self, log_data: dict) -> AgentCallLog:
        ...


class SqlAlchemyAgentCallLogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, log_data: dict) -> AgentCallLog:
        log = AgentCallLog(**log_data)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
