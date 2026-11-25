import logging
import os
from logging.handlers import TimedRotatingFileHandler

logger = logging.getLogger("frontline")


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(f"frontline.{name}")


def setup_logging():
    os.makedirs("logs", exist_ok=True)
    file_handler = TimedRotatingFileHandler("logs/app.log", when="midnight", backupCount=14, encoding="utf-8")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(), file_handler],
        force=True,
    )
    # uvicorn keeps its own loggers, so send those lines to the file as well
    for name in ("uvicorn", "uvicorn.access"):
        logging.getLogger(name).addHandler(file_handler)
    # these are noisy at INFO level
    for name in ("sqlalchemy.engine", "botocore", "httpx"):
        logging.getLogger(name).setLevel(logging.WARNING)