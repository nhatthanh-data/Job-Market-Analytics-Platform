import pandas as pd
from sqlalchemy import text
from src.load.db_connection import get_engine
from unidecode import unidecode
from logs.logger_config import my_logger

logger=my_logger(__name__)
engine = get_engine()


def create_tables():
    """Tạo các bảng nếu chúng chưa tồn tại."""

    queries = [
        """
        CREATE TABLE IF NOT EXISTS sources (
            source_id INT NOT NULL AUTO_INCREMENT,
            source_name VARCHAR(100) NOT NULL,
            PRIMARY KEY (source_id),
            UNIQUE KEY source_name (source_name)
        ) ENGINE=InnoDB
          DEFAULT CHARSET=utf8mb4
          COLLATE=utf8mb4_0900_ai_ci
        """,

        """
        CREATE TABLE IF NOT EXISTS categories (
            category_id INT NOT NULL AUTO_INCREMENT,
            category_name VARCHAR(255) NOT NULL,
            PRIMARY KEY (category_id),
            UNIQUE KEY category_name (category_name)
        ) ENGINE=InnoDB
          DEFAULT CHARSET=utf8mb4
          COLLATE=utf8mb4_0900_ai_ci
        """,

        """
        CREATE TABLE IF NOT EXISTS job_postings (
            job_key BIGINT NOT NULL AUTO_INCREMENT,
            source_id INT NOT NULL,
            source_job_id VARCHAR(100) NOT NULL,
            job_title VARCHAR(500) NOT NULL,
            company VARCHAR(255) DEFAULT NULL,
            location VARCHAR(500) DEFAULT NULL,
            salary_raw VARCHAR(255) DEFAULT NULL,
            min_salary DECIMAL(15,2) DEFAULT NULL,
            max_salary DECIMAL(15,2) DEFAULT NULL,
            salary_currency VARCHAR(10) DEFAULT NULL,
            salary_period VARCHAR(30) DEFAULT NULL,
            salary_type VARCHAR(30) DEFAULT NULL,
            updated_date DATETIME DEFAULT NULL,
            PRIMARY KEY (job_key),
            UNIQUE KEY uq_source_job (source_id, source_job_id),
            CONSTRAINT fk_job_source
                FOREIGN KEY (source_id)
                REFERENCES sources (source_id)
        ) ENGINE=InnoDB
          DEFAULT CHARSET=utf8mb4
          COLLATE=utf8mb4_0900_ai_ci
        """,

        """
        CREATE TABLE IF NOT EXISTS job_posting_categories (
            job_key BIGINT NOT NULL,
            category_id INT NOT NULL,
            PRIMARY KEY (job_key, category_id),
            KEY fk_jpc_category (category_id),
            CONSTRAINT fk_jpc_category
                FOREIGN KEY (category_id)
                REFERENCES categories (category_id),
            CONSTRAINT fk_jpc_job
                FOREIGN KEY (job_key)
                REFERENCES job_postings (job_key)
                ON DELETE CASCADE
        ) ENGINE=InnoDB
          DEFAULT CHARSET=utf8mb4
          COLLATE=utf8mb4_0900_ai_ci
        """
    ]

    try:
        with engine.begin() as connection:
            for query in queries:
                connection.execute(text(query))

        logger.info("Đã kiểm tra và khởi tạo cấu trúc database thành công.")

    except Exception:
        logger.exception("Không thể khởi tạo cấu trúc database.")
        raise


def normalize_category(category):
    return unidecode(str(category)).casefold().strip()

def load_sources(df):
    """Load danh sách nguồn dữ liệu vào bảng sources."""

    sources = df["source"].dropna().unique().tolist()

    query = text("""
        INSERT IGNORE INTO sources (source_name)
        VALUES (:source_name)
    """)

    with engine.begin() as conn:
        for source in sources:
            conn.execute(
                query,
                {"source_name": source}
            )

def load_job_postings(df):
    """Load thông tin công việc vào bảng job_postings."""

    # Lấy mapping source_name -> source_id
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT source_id, source_name
            FROM sources
        """))

        source_mapping = {
            row.source_name: row.source_id
            for row in result
        }

    # Chuẩn hóa dữ liệu trước khi đưa vào MySQL
    records_df = df.copy()

    records_df["updated_date"] = pd.to_datetime(
        records_df["updated_date"],
        errors="coerce"
    )

    records_df = records_df.astype(object).where(
        pd.notna(records_df),
        None
    )

    records = records_df.to_dict(orient="records")

    
    query = text("""
        INSERT INTO job_postings (
            source_id,
            source_job_id,
            job_title,
            company,
            location,
            salary_raw,
            min_salary,
            max_salary,
            salary_currency,
            salary_period,
            salary_type,
            updated_date
        )
        VALUES (
            :source_id,
            :source_job_id,
            :job_title,
            :company,
            :location,
            :salary_raw,
            :min_salary,
            :max_salary,
            :salary_currency,
            :salary_period,
            :salary_type,
            :updated_date
        )
        ON DUPLICATE KEY UPDATE
            job_title = VALUES(job_title),
            company = VALUES(company),
            location = VALUES(location),
            salary_raw = VALUES(salary_raw),
            min_salary = VALUES(min_salary),
            max_salary = VALUES(max_salary),
            salary_currency = VALUES(salary_currency),
            salary_period = VALUES(salary_period),
            salary_type = VALUES(salary_type),
            updated_date = VALUES(updated_date)
    """)


    params = []

    for record in records:

        source_name = record["source"]

        if source_name not in source_mapping:
            raise ValueError(f"Unknown source: {source_name}")

        updated_date = record["updated_date"]

        if updated_date is not None:
            updated_date = updated_date.to_pydatetime()

        params.append({
            "source_id": source_mapping[source_name],
            "source_job_id": str(record["job_id"]),
            "job_title": record["job_title"],
            "company": record["company"],
            "location": record["location"],
            "salary_raw": record["salary_raw"],
            "min_salary": record["min_salary"],
            "max_salary": record["max_salary"],
            "salary_currency": record["salary_currency"],
            "salary_period": record["salary_period"],
            "salary_type": record["salary_type"],
            "updated_date": updated_date
        })

    with engine.begin() as conn:
        if params:
            conn.execute(query, params)



def load_categories(df):
    """Load danh sách ngành nghề vào bảng categories."""

    categories = {}

    for value in df["job_categories"].dropna():

        for category in value.split(","):

            category = category.strip()

            if category:
                normalized_category = normalize_category(category)

                if normalized_category not in categories:
                    categories[normalized_category] = category

    query = text("""
        INSERT IGNORE INTO categories (category_name)
        VALUES (:category_name)
    """)

    with engine.begin() as conn:
        for category in categories.values():
            conn.execute(
                query,
                {"category_name": category}
            )


def load_job_posting_categories(df):
    """Load mối quan hệ giữa công việc và ngành nghề."""

    with engine.connect() as conn:

        # Mapping source + source_job_id -> job_key
        result = conn.execute(text("""
            SELECT
                jp.job_key,
                jp.source_job_id,
                s.source_name
            FROM job_postings jp
            JOIN sources s
                ON jp.source_id = s.source_id
        """))

        job_mapping = {
            (row.source_name, str(row.source_job_id)): row.job_key
            for row in result
        }

        # Mapping category_name -> category_id
        result = conn.execute(text("""
            SELECT category_id, category_name
            FROM categories
        """))

        category_mapping = {
            normalize_category(row.category_name): row.category_id
            for row in result
        }

    with engine.begin() as conn:

        for _, row in df.iterrows():

            source_name = str(row["source"]).strip()
            source_job_id = str(row["job_id"]).strip()

            job_key = job_mapping.get(
                (source_name, source_job_id)
            )

            if job_key is None:
                raise ValueError(
                    f"Job not found: {source_name} - {source_job_id}"
                )

            # Xóa các quan hệ cũ để đồng bộ lại
            conn.execute(
                text("""
                    DELETE FROM job_posting_categories
                    WHERE job_key = :job_key
                """),
                {"job_key": job_key}
            )

            value = row["job_categories"]

            if pd.isna(value):
                continue

            categories = {
                category.strip()
                for category in value.split(",")
                if category.strip()
            }

            for category in categories:

                normalized_category = normalize_category(category)

                category_id = category_mapping.get(
                    normalized_category
                )

                if category_id is None:
                    raise ValueError(
                        f"Category not found: {category}"
                    )

                conn.execute(
                    text("""
                        INSERT IGNORE INTO job_posting_categories (
                            job_key,
                            category_id
                        )
                        VALUES (
                            :job_key,
                            :category_id
                        )
                    """),
                    {
                        "job_key": job_key,
                        "category_id": category_id
                    }
                )

def load_data(df):
    create_tables()
    load_sources(df)
    load_job_postings(df)
    load_categories(df)
    load_job_posting_categories(df)
