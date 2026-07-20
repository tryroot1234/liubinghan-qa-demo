"""统一日志工具：所有模块共用一个 logger，避免重复配置。"""
import logging
import sys


def get_logger(name: str = "auto_test") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        # 避免重复添加 handler
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)-5s] %(name)s: %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
