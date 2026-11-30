import os
import requests
import json


import logging
from logger_config import setup_logging
setup_logging()
logger = logging.getLogger(__name__)

from dotenv import load_dotenv

load_dotenv()

def media_publish(image_url=None, caption=None):
    """
    Publishes a post to a Facebook Page.
    If image_url is provided, publishes a photo with caption.
    Otherwise, publishes a text-only post.
    """
    if not caption and not image_url:
        logger.error("Error: You must provide at least a message or an image_url.")
        return False

    page_id = os.getenv("FB_PAGE_ID", "").strip()
    page_token = os.getenv("FB_PAGE_TOKEN", "").strip()

    if not page_id or not page_token:
        logger.error("Error: Please check FB_PAGE_ID and FB_PAGE_TOKEN in the .env file.")
        return False

    # Select endpoint based on whether an image is provided
    if image_url:
        logger.info(f"▶ Publishing photo to Facebook Page (ID: {page_id})...")
        url = f"https://graph.facebook.com/v23.0/{page_id}/photos"
        payload = {
            "url": image_url,
            "caption": caption or "",
            "access_token": page_token
        }
    else:
        logger.info(f"▶ Publishing text post to Facebook Page (ID: {page_id})...")
        url = f"https://graph.facebook.com/v23.0/{page_id}/feed"
        payload = {
            "message": caption,
            "access_token": page_token
        }

    try:
        resp = requests.post(url, data=payload)
        logger.info(f"  HTTP Status: {resp.status_code}")

        if resp.status_code != 200:
            logger.error("Error publishing to Facebook:")
            logger.error(json.dumps(resp.json(), indent=2, ensure_ascii=False))
            return False

        logger.info("Post successfully published to Facebook!")
        return True

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return False

if __name__ == "__main__":
    media_publish(caption="Hello World!")