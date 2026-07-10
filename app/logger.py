"""
logger.py
----------

Logging configuration for the Simple AI Agent.
"""

import logging
import os
from config import Config


class Logger:
    """
    Logger class for the application.
    """

    def __init__(self):

        # Create logs folder if it doesn't exist
        os.makedirs(Config.LOG_FOLDER, exist_ok=True)

        # Configure logger
        logging.basicConfig(
            filename=Config.LOG_FILE,
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        self.logger = logging.getLogger(Config.APP_NAME)

    # --------------------------------------------------
    # INFO
    # --------------------------------------------------

    def info(self, message):
        self.logger.info(message)

    # --------------------------------------------------
    # WARNING
    # --------------------------------------------------

    def warning(self, message):
        self.logger.warning(message)

    # --------------------------------------------------
    # ERROR
    # --------------------------------------------------

    def error(self, message):
        self.logger.error(message)

    # --------------------------------------------------
    # DEBUG
    # --------------------------------------------------

    def debug(self, message):
        self.logger.debug(message)

    def critical(self, message):
        self.logger.critical(message)


logger = Logger()

if __name__ == "__main__":

    logger.info("AI Agent Started")

    logger.info("User asked: What is Artificial Intelligence?")

    logger.warning("This is a warning message.")

    logger.error("This is an error message.")

    logger.debug("Debug message.")

    logger.critical("Critical system error.")

    print("Logs written successfully!")