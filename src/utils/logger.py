from loguru import logger
import sys
from pathlib import Path

# Set up log file path
log_file = Path(__file__).parent.parent / "logs" / "app.log"
log_file.parent.mkdir(exist_ok=True)  # create logs folder if it doesn't exist

# Configure logger
logger.remove()  # Remove default logger
logger.add(sys.stdout, colorize=True, format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}")
logger.add(log_file, rotation="10 MB", retention="7 days", format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}", level="INFO")

def setup_logger():
    """
    Returns a configured logger instance.
    """
    return logger
