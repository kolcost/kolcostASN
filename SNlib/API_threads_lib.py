import os
import json
import time
import requests
import logging
from dotenv import load_dotenv
from logger_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

load_dotenv()


def media_publish(caption=None, image_url=None):
    """
    Publishes a post to Threads API.
    Supports text-only posts and image posts with text.
    """
    if not caption and not image_url:
        logger.error("Error: You must provide at least text or an image_url.")
        return False

    user_id = os.getenv("THREADS_USER_ID", "").strip()
    access_token = os.getenv("THREADS_ACCESS_TOKEN", "").strip()

    if not user_id or not access_token:
        logger.error("Error: Please check THREADS_USER_ID and THREADS_ACCESS_TOKEN in the .env file.")
        return False

    if image_url:
        logger.info("▶ Step 1: Creating IMAGE container for Threads...")
        media_type = "IMAGE"
        create_payload = {
            "media_type": media_type,
            "image_url": image_url,
            "text": caption or "",
            "access_token": access_token
        }
    else:
        logger.info("▶ Step 1: Creating TEXT container for Threads...")
        media_type = "TEXT"
        create_payload = {
            "media_type": media_type,
            "text": caption,
            "access_token": access_token
        }

    create_url = f"https://graph.threads.net/v1.0/{user_id}/threads"

    try:
        create_resp = requests.post(create_url, data=create_payload)
        logger.info(f"  HTTP Status: {create_resp.status_code}")

        if create_resp.status_code != 200:
            logger.error("Error creating container:")
            logger.error(json.dumps(create_resp.json(), indent=2, ensure_ascii=False))
            return False

        creation_id = create_resp.json().get("id")
        logger.info(f"Container created. ID: {creation_id}")

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return False

    logger.info("Waiting 5 seconds for Threads to process the media...")
    time.sleep(5)

    logger.info("▶ Step 2: Publishing post to Threads feed...")
    publish_url = f"https://graph.threads.net/v1.0/{user_id}/threads_publish"
    publish_payload = {
        "creation_id": creation_id,
        "access_token": access_token
    }

    try:
        publish_resp = requests.post(publish_url, data=publish_payload)
        logger.info(f"  HTTP Status: {publish_resp.status_code}")

        if publish_resp.status_code != 200:
            logger.error("Error publishing post:")
            logger.error(json.dumps(publish_resp.json(), indent=2, ensure_ascii=False))
            return False

        logger.info("Post successfully published to Threads!")
        logger.info("Server response: " + json.dumps(publish_resp.json(), ensure_ascii=False))
        return True

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return False


if __name__ == "__main__":
    media_publish(caption="hello world")