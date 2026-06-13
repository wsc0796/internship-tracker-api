from typing import Protocol

from sqlalchemy.orm import Session

from src.models.ai_call_log import AiCallLog


class AiCallLogRepository(Protocol):
    def create(self, log_data: dict) -> AiCallLog:
        ...


class SqlAlchemyAiCallLogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, log_data: dict) -> AiCallLog:
        log = AiCallLog(**log_data)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
