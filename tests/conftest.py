import pytest
from decimal import Decimal
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session

from app.core.config import settings
from app.database.connection import Base, get_db
from app.database.models import User, UserProfile, Category
from app.services.product_service import seed_categories_if_empty
from app.core.security import hash_password, create_access_token
from app.core.rate_limit import rate_limiter
from app.main import app

@pytest.fixture(autouse=True)
def reset_rate_limiter_cache():
    rate_limiter._fallback_cache.clear()

# Create in-memory SQLite database for isolated test execution
TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True
)

@event.listens_for(test_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="session", autouse=True)
def init_test_db():
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    seed_categories_if_empty(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def test_buyer(db_session: Session) -> User:
    buyer = User(
        email="buyer_test@dealbridge.ai",
        hashed_password=hash_password("Password123!"),
        is_active=True,
        is_verified=True,
        is_admin=False,
        is_seller=False
    )
    db_session.add(buyer)
    db_session.flush()
    profile = UserProfile(user_id=buyer.id, full_name="Test Buyer", city="Karachi")
    db_session.add(profile)
    db_session.commit()
    db_session.refresh(buyer)
    return buyer

@pytest.fixture
def test_seller(db_session: Session) -> User:
    seller = User(
        email="seller_test@dealbridge.ai",
        hashed_password=hash_password("Password123!"),
        is_active=True,
        is_verified=True,
        is_admin=False,
        is_seller=True
    )
    db_session.add(seller)
    db_session.flush()
    profile = UserProfile(user_id=seller.id, full_name="Verified Tech Store", city="Karachi")
    db_session.add(profile)
    db_session.commit()
    db_session.refresh(seller)
    return seller

@pytest.fixture
def test_admin(db_session: Session) -> User:
    admin = User(
        email="admin_test@dealbridge.ai",
        hashed_password=hash_password("AdminSecret123!"),
        is_active=True,
        is_verified=True,
        is_admin=True,
        is_seller=True
    )
    db_session.add(admin)
    db_session.flush()
    profile = UserProfile(user_id=admin.id, full_name="Marketplace Admin", city="Islamabad")
    db_session.add(profile)
    db_session.commit()
    db_session.refresh(admin)
    return admin

@pytest.fixture
def buyer_token(test_buyer: User) -> str:
    return create_access_token({"sub": str(test_buyer.id), "email": test_buyer.email, "is_admin": False})

@pytest.fixture
def seller_token(test_seller: User) -> str:
    return create_access_token({"sub": str(test_seller.id), "email": test_seller.email, "is_admin": False})

@pytest.fixture
def admin_token(test_admin: User) -> str:
    return create_access_token({"sub": str(test_admin.id), "email": test_admin.email, "is_admin": True})

@pytest.fixture
def buyer_headers(buyer_token: str) -> dict:
    return {"Authorization": f"Bearer {buyer_token}"}

@pytest.fixture
def seller_headers(seller_token: str) -> dict:
    return {"Authorization": f"Bearer {seller_token}"}

@pytest.fixture
def admin_headers(admin_token: str) -> dict:
    return {"Authorization": f"Bearer {admin_token}"}
