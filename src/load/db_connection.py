import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH)


def get_engine():
    """Tạo SQLAlchemy Engine kết nối đến MySQL."""

    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")

    # Kiểm tra các biến môi trường
    required_vars = {
        "DB_HOST": db_host,
        "DB_PORT": db_port,
        "DB_USER": db_user,
        "DB_PASSWORD": db_password,
        "DB_NAME": db_name,
    }

    missing_vars = [
        key for key, value in required_vars.items()
        if value is None or value == ""
    ]

    if missing_vars:
        raise ValueError(
            f"Missing environment variables: {missing_vars}"
        )

    # Tạo URL kết nối
    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=db_user,
        password=db_password,
        host=db_host,
        port=int(db_port),
        database=db_name,
    )

    # Tạo Engine
    engine = create_engine(
        connection_url,
        pool_pre_ping=True,
        pool_recycle=3600,
    )

    return engine


def test_connection():
    """Kiểm tra kết nối MySQL."""

    engine = get_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT DATABASE()")
            )

            database_name = result.scalar()

            print(f"Connected successfully: {database_name}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_connection()
