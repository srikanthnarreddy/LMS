import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.core.security import hash_password
from app.models.user import User, Role, ProductType

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool,
)


@event.listens_for(engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, _):
    # SQLite ignores foreign keys unless asked; Postgres always enforces them.
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def executive(db_session):
    user = User(username="exec1", full_name="Test Exec",
                password_hash=hash_password("demo1234"), role=Role.executive)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def cards_agent(db_session):
    user = User(username="cards1", full_name="Cards Agent", team=ProductType.cards,
                password_hash=hash_password("demo1234"), role=Role.team_member)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def auth_header(client, username: str) -> dict:
    resp = client.post("/api/v1/auth/login", json={"username": username, "password": "demo1234"})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
