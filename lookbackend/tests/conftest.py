import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401 - populate Base.metadata before create_all
from app.api.deps import get_current_parent
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
from app.models.parent import Parent
from app.models.role import Role

engine = create_engine(
    "sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture()
def test_parent(db_session):
    role = Role(name="parent", description="parent")
    db_session.add(role)
    db_session.flush()
    parent = Parent(
        email="test@example.com",
        hashed_password="not-a-real-hash",
        full_name="Test Parent",
        role_id=role.id,
        is_verified=True,
    )
    db_session.add(parent)
    db_session.commit()
    db_session.refresh(parent)
    return parent


@pytest.fixture()
def client(db_session, test_parent):
    fastapi_app.dependency_overrides[get_db] = lambda: db_session
    fastapi_app.dependency_overrides[get_current_parent] = lambda: test_parent
    with TestClient(fastapi_app) as test_client:
        yield test_client
    fastapi_app.dependency_overrides.clear()


@pytest.fixture()
def test_child(db_session, test_parent):
    import datetime

    from app.models.child import Child

    child = Child(parent_id=test_parent.id, name="Kiddo", date_of_birth=datetime.date(2015, 1, 1))
    db_session.add(child)
    db_session.commit()
    db_session.refresh(child)
    return child
