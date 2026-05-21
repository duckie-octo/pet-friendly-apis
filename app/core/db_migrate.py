from sqlalchemy import inspect, text

from app.core.database import engine
from app.models.booking import User


def ensure_auth_schema() -> None:
    """Add Hashed_Password to users if missing; create tables for new installs."""
    User.__table__.create(bind=engine, checkfirst=True)

    inspector = inspect(engine)
    if not inspector.has_table("users"):
        return

    columns = {col["name"] for col in inspector.get_columns("users")}
    if "Hashed_Password" in columns:
        return

    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN Hashed_Password TEXT"))
