import logging 
from logging.handlers import RotatingFileHandler
from pathlib import Path

project_root=Path(__file__).resolve().parent.parent
logs_file=project_root/'logs'/'logging.log'

def my_logger(name)->logging.Logger:
    logger=logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    formater=logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%d/%m/%Y %H:%M:%S'
    )

    file_handler=RotatingFileHandler(
        logs_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formater)

    stream_handler=logging.StreamHandler()
    stream_handler.setLevel(logging.DEBUG)
    stream_handler.setFormatter(formater)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    logger.propagate=False

    return logger