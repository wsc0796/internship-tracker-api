from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import StaticPool, create_engine
from sqlalchemy.orm import sessionmaker

import src.models.ai_call_log  # noqa: F401 — register ORM model
import src.models.application  # noqa: F401
import src.models.company  # noqa: F401
import src.models.job  # noqa: F401
import src.models.knowledge_document  # noqa: F401
import src.models.resume  # noqa: F401
import src.models.agent_call_log  # noqa: F401
import src.models.study_task  # noqa: F401
from src.database import Base, get_db
from src.main import app


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
