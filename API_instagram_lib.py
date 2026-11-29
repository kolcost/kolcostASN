import os
import json
import sys
import time
import requests
from dotenv import load_dotenv

load_dotenv()

def publish_to_instagram(image_url="https://picsum.photos/1080", caption=None):
    """
    Publishes an image to Instagram via the Facebook Graph API.

    :param image_url: (str) Public URL of the image. If None, falls back to .env.
    :param caption: (str) Text for the post.
    :return: (bool) True if successful, False otherwise.
    """
    ig_user_id = os.getenv("IG_USER_ID", "").strip()
    ig_access_token = os.getenv("IG_ACCESS_TOKEN", "").strip()

    final_image_url = image_url

    if not ig_user_id or not ig_access_token or not final_image_url:
        print(" Error: Please check IG_USER_ID, IG_ACCESS_TOKEN, and IG_IMAGE_URL in the .env file.", file=sys.stderr)
        return False

    print(f"▶ Step 1: Creating media container for: {final_image_url}")
    create_url = f"https://graph.facebook.com/v23.0/{ig_user_id}/media"
    create_payload = {
        "image_url": final_image_url,
        "caption": caption,
        "access_token": ig_access_token
    }

    try:
        create_resp = requests.post(create_url, data=create_payload)
        print(f"  HTTP Status: {create_resp.status_code}")

        if create_resp.status_code != 200:
            print("Error creating container:", file=sys.stderr)
            print(json.dumps(create_resp.json(), indent=2, ensure_ascii=False))
            return False

        creation_id = create_resp.json().get("id")
        print(f"Container created successfully. ID: {creation_id}")

    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}", file=sys.stderr)
        return False

    print("Waiting 10 seconds for Instagram to process the image...")
    time.sleep(10)

    print("▶ Step 2: Publishing post to feed...")
    publish_url = f"https://graph.facebook.com/v23.0/{ig_user_id}/media_publish"
    publish_payload = {
        "creation_id": creation_id,
        "access_token": ig_access_token
    }

    try:
        publish_resp = requests.post(publish_url, data=publish_payload)
        print(f"  HTTP Status: {publish_resp.status_code}")

        if publish_resp.status_code != 200:
            print("Error publishing post:", file=sys.stderr)
            print(json.dumps(publish_resp.json(), indent=2, ensure_ascii=False))
            return False

        print("Post successfully published to Instagram!")
        print("Server response:", json.dumps(publish_resp.json(), indent=2, ensure_ascii=False))
        return True

    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}", file=sys.stderr)
        return False



if "__main__" == __name__:
    publish_to_instagram(caption='Test post')