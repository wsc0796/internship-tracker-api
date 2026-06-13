from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from src.database import Base


class AgentCallLog(Base):
    __tablename__ = "agent_call_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    job_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resume_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    message_summary: Mapped[str] = mapped_column(String(200), default="")
    tools_called: Mapped[str] = mapped_column(
        String, default="[]", server_default="[]"
    )
    iterations: Mapped[int] = mapped_column(Integer, default=0)
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    error_message: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
