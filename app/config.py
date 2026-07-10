"""
config.py
----------

Central configuration file for the Simple AI Agent.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# AI Provider
AI_PROVIDER = "NativelyAI"


class Config:
    """
    Configuration class for the application.
    """

    APP_NAME = "Simple AI Agent"
    APP_VERSION = "1.0.0"
    DEBUG = True

    NATIVELY_API_KEY = os.getenv("NATIVELY_API_KEY", "")

    MODEL_NAME = os.getenv(
        "MODEL_NAME",
        "gpt-4.1-mini"
    )

    MAX_TOKENS = int(
        os.getenv(
            "MAX_TOKENS",
            "1000"
        )
    )

    TEMPERATURE = float(
        os.getenv(
            "TEMPERATURE",
            "0.7"
        )
    )

    REQUEST_TIMEOUT = int(
        os.getenv(
            "REQUEST_TIMEOUT",
            "60"
        )
    )
    DATABASE_FOLDER = "database"
    DATABASE_NAME = "ai_agent.db"

    DATABASE_PATH = os.path.join(
        DATABASE_FOLDER,
        DATABASE_NAME
    )
    INPUT_FOLDER = "input"
    OUTPUT_FOLDER = "output"

    INPUT_FILE = os.path.join(
        INPUT_FOLDER,
        "tasks.json"
    )

    OUTPUT_FILE = os.path.join(
        OUTPUT_FOLDER,
        "results.json"
    )

    UPLOAD_FOLDER = "uploads"

    LOG_FOLDER = "logs"

    LOG_FILE = os.path.join(
        LOG_FOLDER,
        "app.log"
    )
    HOST = "127.0.0.1"
    PORT = 8000
    ENABLE_CHAT = True
    ENABLE_MEMORY = True
    ENABLE_DATABASE = True
    ENABLE_CODE_GENERATION = True
    ENABLE_CODE_EXPLANATION = True
    ENABLE_TRANSLATION = True
    ENABLE_SUMMARIZATION = True
    ENABLE_FILE_UPLOAD = True
    ENABLE_CHAT_HISTORY = True
for folder in [
    Config.DATABASE_FOLDER,
    Config.INPUT_FOLDER,
    Config.OUTPUT_FOLDER,
    Config.UPLOAD_FOLDER,
    Config.LOG_FOLDER,
]:
    os.makedirs(folder, exist_ok=True)

if __name__ == "__main__":

    print("=" * 50)
    print(Config.APP_NAME)
    print("=" * 50)

    print("Application :", Config.APP_NAME)
    print("Version     :", Config.APP_VERSION)
    print("AI Provider :", AI_PROVIDER)
    print("Model       :", Config.MODEL_NAME)
    print("Database    :", Config.DATABASE_PATH)
    print("Input File  :", Config.INPUT_FILE)
    print("Output File :", Config.OUTPUT_FILE)
    print("Log File    :", Config.LOG_FILE)
    print("Host        :", Config.HOST)
    print("Port        :", Config.PORT)