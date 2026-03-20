import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(name: str = "trading_bot") -> logging.Logger:
    os.makedirs("logs", exist_ok=True)

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # avoid duplicate handlers on re-import

    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        "[%(asctime)s] [%(levelname)-8s] [%(module)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Rotating file handler — max 5MB, keep 3 backups
    fh = RotatingFileHandler(
        "logs/trading.log", maxBytes=5 * 1024 * 1024, backupCount=3
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)

    # Separate error-only log for quick debugging
    eh = RotatingFileHandler(
        "logs/errors.log", maxBytes=2 * 1024 * 1024, backupCount=2
    )
    eh.setLevel(logging.ERROR)
    eh.setFormatter(fmt)

    # Console — INFO only, clean
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)

    logger.addHandler(fh)
    logger.addHandler(eh)
    logger.addHandler(ch)

    return logger
