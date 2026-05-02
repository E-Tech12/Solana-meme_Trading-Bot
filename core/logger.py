import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)


# -------------------------
# Main Bot Logger
# -------------------------
logger = logging.getLogger("meme_bot")
logger.setLevel(logging.INFO)

if not logger.handlers:

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    file_handler = RotatingFileHandler(
        f"{LOG_DIR}/bot.log",
        maxBytes=5_000_000,
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s | %(message)s"
    )

    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)


# -------------------------
# Trade Audit Logger
# -------------------------
trade_logger = logging.getLogger("trades")
trade_logger.setLevel(logging.INFO)

if not trade_logger.handlers:

    trade_file = RotatingFileHandler(
        f"{LOG_DIR}/trades.log",
        maxBytes=5_000_000,
        backupCount=10
    )

    trade_format = logging.Formatter(
        "%(asctime)s | %(message)s"
    )

    trade_file.setFormatter(trade_format)

    trade_logger.addHandler(trade_file)



# -------------------------
# Helper Functions
# -------------------------

def log_info(message):
    logger.info(message)


def log_warning(message):
    logger.warning(message)


def log_error(message):
    logger.error(message)


def log_trade(
    trade_id,
    wallet,
    ca,
    action,
    amount,
    price,
    tx_sig,
    pnl=None
):
    msg = (
        f"TRADE_ID={trade_id} | "
        f"WALLET={wallet} | "
        f"ACTION={action} | "
        f"CA={ca} | "
        f"AMOUNT={amount} | "
        f"PRICE={price} | "
        f"TX={tx_sig} | "
        f"PNL={pnl}"
    )

    trade_logger.info(msg)