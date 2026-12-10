import time
import logging
from dotenv import load_dotenv
from logger_config import setup_logging

from SNlib.API_facebook_lib import media_publish as fb_publish
from SNlib.API_instagram_lib import media_publish as ig_publish
from SNlib.API_telegrambot_lib import media_publish as tg_publish
from SNlib.API_threads_lib import media_publish as th_publish

setup_logging()
logger = logging.getLogger(__name__)

load_dotenv()


def ASN(caption=None, image_url=None):
    """
    Publishes a post sequentially to all social networks (Facebook, Instagram, Telegram, Threads).
    If image_url is not provided, generates a random image URL for each platform.
    """
    if not caption and not image_url:
        logger.error("Error: You must provide at least a caption or an image_url.")
        return False

    targets = [
        ("Facebook", "1080/360", lambda img: fb_publish(caption=caption,image_url=img)),
        ("Instagram", "1080", lambda img: ig_publish(caption=caption,image_url=img)),
        ("Telegram", "1080/360", lambda img: tg_publish(caption=caption, image_url=img)),
        ("Threads", "1080/360", lambda img: th_publish(caption=caption, image_url=img)),
    ]

    all_ok = True
    for name, size, publish_fn in targets:
        current_image = image_url or f"https://picsum.photos/{size}?random={int(time.time() * 1000)}"
        logger.info(f"▶ Publishing post to {name}...")

        try:
            result = publish_fn(current_image)
            if not result:
                logger.error(f"Error publishing to {name}.")
                all_ok = False
            else:
                logger.info(f"Post successfully published to {name}!")
        except Exception as e:
            logger.error(f"Error publishing to {name}: {e}")
            all_ok = False

    return all_ok


if __name__ == "__main__":
    post_text = """

Hello World!

"""
    ASN(caption=post_text)
