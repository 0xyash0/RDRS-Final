
from loguru import logger
from app.core.config import BASE_DIR, config


def setup_logger():

    log_settings = config["logging"]
    log_directory = BASE_DIR / log_settings["directory"]

    log_directory.mkdir(parents=True, exist_ok=True)

    channels = ["system", "events", "alerts", "errors", "audit"]

    logger.remove()

    for channel in channels:
        logger.add(
            log_directory / f"{channel}.log",
            rotation=log_settings["rotation"],
            retention=log_settings["retention"],
            filter=lambda record, name=channel: (
                record["extra"].get("channel") == name
            )
        )

    return logger


log = setup_logger()
