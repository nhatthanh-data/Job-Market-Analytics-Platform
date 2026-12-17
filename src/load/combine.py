import pandas as pd
from logs.logger_config import my_logger

logger = my_logger(__name__)


EXPECTED_COLUMNS = [
    "job_id",
    "job_title",
    "company",
    "location",
    "salary_raw",
    "min_salary",
    "max_salary",
    "salary_currency",
    "salary_period",
    "salary_type",
    "updated_date",
    "job_categories"
]


def combine_jobs(vietnamworks_df, careerviet_df):
    try:
        if not isinstance(vietnamworks_df, pd.DataFrame):
            raise TypeError("vietnamworks_df phải là pandas DataFrame")

        if not isinstance(careerviet_df, pd.DataFrame):
            raise TypeError("careerviet_df phải là pandas DataFrame")

        if list(vietnamworks_df.columns) != EXPECTED_COLUMNS:
            raise ValueError(
                "Schema của vietnamworks không đúng yêu cầu"
            )

        if list(careerviet_df.columns) != EXPECTED_COLUMNS:
            raise ValueError(
                "Schema của careerviet không đúng yêu cầu"
            )

        if vietnamworks_df.empty and careerviet_df.empty:
            raise ValueError("Cả hai DataFrame đều không có dữ liệu")

        vietnamworks_df = vietnamworks_df.assign(
            source="VietnamWorks"
        )

        careerviet_df = careerviet_df.assign(
            source="CareerViet"
        )

        combined_df = pd.concat(
            [vietnamworks_df, careerviet_df],
            ignore_index=True
        )

        combined_df["source"] = combined_df["source"].astype("string")

        expected_rows = len(vietnamworks_df) + len(careerviet_df)

        if len(combined_df) != expected_rows:
            raise ValueError("Số lượng dòng sau khi combine không khớp")

        logger.info(
            "Combine thành công: %s dòng, %s cột",
            combined_df.shape[0],
            combined_df.shape[1]
        )

        logger.info(
            "Số lượng bản ghi theo nguồn:\n%s",
            combined_df["source"].value_counts().to_dict()
        )

        return combined_df

    except Exception:
        logger.exception("Combine dữ liệu thất bại")
        raise
