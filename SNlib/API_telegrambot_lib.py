import os
import time
import requests
import logging
from dotenv import load_dotenv

from logger_config import setup_logging

setup_logging()

load_dotenv()
logger = logging.getLogger(__name__)


def media_publish(caption, image_url=None, thread_id=None) -> bool:
    """
    Отправляет текст или фото с текстом в несколько каналов.
    :param caption: Текст сообщения (или подпись к фото).
    :param image_url: (опционально) Публичная ссылка на картинку.
    :param thread_id: (опционально) ID темы (топика), если нужно писать в конкретную ветку.
    """
    bot_token = os.getenv("TG_BOT_TOKEN", "").strip()

    chat_ids_str = os.getenv("TG_CHAT_IDS", "")
    chat_ids = [cid.strip() for cid in chat_ids_str.split(",") if cid.strip()]

    if not bot_token or not chat_ids:
        logger.error("Error: Check TG_BOT_TOKEN and TG_CHAT_IDS in .env")
        return False

    if image_url:
        url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
        payload = {
            "chat_id": chat_ids[0],
            "photo": image_url,
            "caption": caption,
            "parse_mode": "HTML"
        }
        action = "Photo+Text"
    else:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": chat_ids[0],
            "text": caption,
            "parse_mode": "HTML"
        }
        action = "Text"

    if thread_id is not None:
        payload["message_thread_id"] = thread_id

    all_sent = True
    for chat_id in chat_ids:
        payload["chat_id"] = chat_id

        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                logger.info(f"Sent ({action}) to {chat_id}")
            else:
                logger.error(f"Failed to send to {chat_id}: {response.text}")
                all_sent = False
        except Exception as e:
            logger.error(f"Network error for {chat_id}: {e}")
            all_sent = False
    return all_sent


if __name__ == "__main__":
    test_message = "test_message"

    test_image = f"https://picsum.photos/1080/360?random={int(time.time())}"
    media_publish(test_message, image_url=test_image)