from pathlib import Path
from logs.logger_config import my_logger
from src.extract.careerviet_scraper import extract_careerviet
from src.extract.vietnamworks_scraper import extract_vietnamworks
from src.transform.common import read_file
from src.transform.transform_careerviet import transform_careerviet
from src.transform.transform_vietnamworks import transform_vietnamworks
from src.load.combine import combine_jobs
from src.load.load import load_data
from datetime import datetime

today=datetime.now().strftime('%d-%m-%Y')
careerviet_raw=f'careerviet_raw_{today}.jsonl'
vietnamworks_raw=f'vietnamworks_raw_{today}.json'
PROJECT_ROOT = Path(__file__).resolve().parent
CAREERVIET_PATH = PROJECT_ROOT / "data"/"raw"/"careerviet"/careerviet_raw
VIETNAMWORKS_PATH = PROJECT_ROOT / "data"/"raw"/"vietnamworks"/vietnamworks_raw

logger = my_logger(__name__)

def main():
    try:
        logger.info("Pipeline bắt đầu chạy")

        # Scraping
        extract_careerviet()
        extract_vietnamworks()
        
        # Transform CareerViet
        careerviet_raw = read_file(CAREERVIET_PATH, "jsonl")
        careerviet_df = transform_careerviet(careerviet_raw)

        # Transform VietnamWorks
        vietnamworks_raw = read_file(VIETNAMWORKS_PATH, "json")
        vietnamworks_df = transform_vietnamworks(vietnamworks_raw)

        # Combine
        combined_df = combine_jobs(vietnamworks_df, careerviet_df)

        # Save
        data=f'combined_jobs_{today}.csv'
        output_path = PROJECT_ROOT / "data"/"processed"/data
        output_path.parent.mkdir(parents=True, exist_ok=True)
        combined_df.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        # Load
        load_data(combined_df)
        logger.info("Tải dữ liệu vào database thành công")
        logger.info("Quá trình xử lý dữ liệu đã hoàn tất")

        return combined_df
        
    except Exception:
        logger.exception("Quy trình xử lý dữ liệu gặp lỗi")
        raise

if __name__ == "__main__":
    main()
