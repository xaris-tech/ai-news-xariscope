import requests
import logging
from pathlib import Path
from datetime import datetime
from config import config

logger = logging.getLogger(__name__)

FB_GRAPH_URL = "https://graph.facebook.com/v19.0"


def post(caption: str, image_path: str | None = None, max_retries: int = 3) -> str | None:
    """Post to Facebook Page. If image_path provided, post photo; otherwise text-only."""
    if not caption:
        logger.warning("Missing caption for posting")
        return None

    if image_path:
        return post_photo(caption, image_path, max_retries)
    else:
        return post_text(caption, max_retries)


def post_text(caption: str, max_retries: int = 3) -> str | None:
    """Post text-only to Facebook Page."""
    url = f"{FB_GRAPH_URL}/{config.FB_PAGE_ID}/feed"

    for attempt in range(max_retries):
        try:
            logger.info(f"Posting text to Facebook (attempt {attempt + 1}/{max_retries})")

            data = {
                "access_token": config.FB_PAGE_ACCESS_TOKEN,
                "message": caption
            }

            response = requests.post(url, data=data, timeout=60)
            result = response.json()

            if response.status_code == 200 and "id" in result:
                post_id = result["id"]
                post_url = f"https://www.facebook.com/{config.FB_PAGE_ID}/posts/{post_id}"

                log_to_csv(caption, post_id, "posted")

                logger.info(f"Posted successfully! Post ID: {post_id}")
                logger.info(f"Post URL: {post_url}")
                return post_url

            else:
                logger.error(f"FB API error: {result}")
                if attempt < max_retries - 1:
                    continue

        except Exception as e:
            logger.error(f"Post error: {e}")
            if attempt < max_retries - 1:
                continue

    return None


def post_photo(caption: str, image_path: str, max_retries: int = 3) -> str | None:
    """Post photo with caption to Facebook Page."""
    url = f"{FB_GRAPH_URL}/{config.FB_PAGE_ID}/photos"

    for attempt in range(max_retries):
        try:
            logger.info(f"Posting to Facebook (attempt {attempt + 1}/{max_retries})")

            with open(image_path, "rb") as img:
                files = {"source": img}
                data = {
                    "access_token": config.FB_PAGE_ACCESS_TOKEN,
                    "message": caption
                }

                response = requests.post(url, files=files, data=data, timeout=120)
                result = response.json()

                if response.status_code == 200 and "id" in result:
                    post_id = result["id"]
                    post_url = f"https://www.facebook.com/{config.FB_PAGE_ID}/posts/{post_id}"

                    log_to_csv(caption, post_id, "posted")

                    logger.info(f"Posted successfully! Post ID: {post_id}")
                    logger.info(f"Post URL: {post_url}")
                    return post_url

                else:
                    logger.error(f"FB API error: {result}")
                    if attempt < max_retries - 1:
                        continue

        except Exception as e:
            logger.error(f"Post error: {e}")
            if attempt < max_retries - 1:
                continue

    return None


def log_to_csv(caption: str, post_id: str, status: str):
    """Append result to posts_log.csv"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    preview = caption[:50].replace(",", ";").replace("\n", " ") if caption else ""

    row = f"{timestamp},{post_id},{status},{preview}\n"

    try:
        with open(config.LOG_FILE, "a", encoding="utf-8") as f:
            f.write(row)
        logger.debug("Logged to CSV")
    except Exception as e:
        logger.error(f"CSV log error: {e}")


def log_skipped(caption: str, reason: str):
    """Log skipped/rejected posts."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    preview = caption[:50].replace(",", ";").replace("\n", " ") if caption else ""

    row = f"{timestamp},N/A,{reason},{preview}\n"

    try:
        with open(config.LOG_FILE, "a", encoding="utf-8") as f:
            f.write(row)
    except Exception as e:
        logger.error(f"CSV log error: {e}")


if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)

    if len(sys.argv) < 2:
        print("Usage: python fb_poster.py <caption> [image_path]")
        sys.exit(1)

    caption = sys.argv[1]
    image_path = sys.argv[2] if len(sys.argv) > 2 else None
    url = post(caption, image_path)
    print(f"Post URL: {url}")