import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

project_root = Path(__file__).resolve().parent.parent
logs_file = project_root / 'logs' / 'logging.log'

def my_logger(name) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%d/%m/%Y %H:%M:%S'
    )

    # Sử dụng múi giờ Việt Nam (UTC+7)
    formatter.converter = lambda timestamp: datetime.fromtimestamp(
        timestamp,
        tz=ZoneInfo('Asia/Ho_Chi_Minh')
    ).timetuple()

    file_handler = RotatingFileHandler(
        logs_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.DEBUG)
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    logger.propagate = False

    return logger