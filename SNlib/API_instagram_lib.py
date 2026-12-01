import os
import json
import sys
import time
import requests

import logging
from logger_config import setup_logging
setup_logging()
logger = logging.getLogger(__name__)

from dotenv import load_dotenv

load_dotenv()

def media_publish(image_url="https://picsum.photos/1080", caption=None):
    """
    Publishes an image to Instagram via the Facebook Graph API.

    :type caption: str
    :param image_url: (str) Public URL of the image. If None, falls back to .env.
    :param caption: (str) Text for the post.
    :return: (bool) True if successful, False otherwise.
    """
    if caption is None:
        logger.error("No caption provided")
        return False

    ig_user_id = os.getenv("IG_USER_ID", "").strip()
    ig_access_token = os.getenv("IG_ACCESS_TOKEN", "").strip()

    final_image_url = image_url

    if not ig_user_id or not ig_access_token or not final_image_url:
        logger.error(" Error: Please check IG_USER_ID, IG_ACCESS_TOKEN, and IG_IMAGE_URL in the .env file.")
        return False

    logger.info(f"▶ Step 1: Creating media container for: {final_image_url}")
    create_url = f"https://graph.facebook.com/v23.0/{ig_user_id}/media"
    create_payload = {
        "image_url": final_image_url,
        "caption": caption,
        "access_token": ig_access_token
    }

    try:
        create_resp = requests.post(create_url, data=create_payload)
        logger.info(f"  HTTP Status: {create_resp.status_code}")

        if create_resp.status_code != 200:
            logger.error("Error creating container:")
            print(json.dumps(create_resp.json(), indent=2, ensure_ascii=False))
            return False

        creation_id = create_resp.json().get("id")
        logger.info(f"Container created successfully. ID: {creation_id}")

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return False

    logger.info("Waiting 10 seconds for Instagram to process the image...")
    time.sleep(10)

    logger.info("▶ Step 2: Publishing post to feed...")
    publish_url = f"https://graph.facebook.com/v23.0/{ig_user_id}/media_publish"
    publish_payload = {
        "creation_id": creation_id,
        "access_token": ig_access_token
    }

    try:
        publish_resp = requests.post(publish_url, data=publish_payload)
        logger.info(f"  HTTP Status: {publish_resp.status_code}")

        if publish_resp.status_code != 200:
            logger.error("Error publishing post:")
            logger.error(json.dumps(publish_resp.json(), indent=2, ensure_ascii=False))
            return False

        logger.info("Post successfully published to Instagram!")
        return True

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return False



if "__main__" == __name__:
    media_publish(caption='Test post')