import time
import logging
from pathlib import Path
from telegram import Bot
from telegram.error import TelegramError
from config import config

logger = logging.getLogger(__name__)

POLL_INTERVAL = 5
MAX_WAIT_SECONDS = 600


def review(caption: str, image_path: str, max_retries: int = 3) -> bool:
    """Send draft to Telegram and wait for approval/rejection."""
    if not caption or not image_path:
        logger.warning("Missing caption or image for approval")
        return False

    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)

    for attempt in range(max_retries):
        try:
            logger.info(f"Sending for approval (attempt {attempt + 1}/{max_retries})")

            with open(image_path, "rb") as img:
                msg = bot.send_photo(
                    chat_id=config.TELEGRAM_CHAT_ID,
                    photo=img,
                    caption=f"📝 *Draft Post Preview*\n\n{caption}\n\nReply with /approve or /reject",
                    parse_mode="Markdown"
                )

            logger.info(f"Sent to Telegram. Message ID: {msg.message_id}")
            break

        except TelegramError as e:
            logger.error(f"Telegram send error: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return False
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return False

    start_time = time.time()
    last_update_id = msg.message_id

    logger.info(f"Waiting for approval (max {MAX_WAIT_SECONDS}s)...")

    while time.time() - start_time < MAX_WAIT_SECONDS:
        try:
            updates = bot.get_updates(offset=last_update_id + 1, timeout=0)

            for update in updates:
                last_update_id = update.update_id
                if update.message and update.message.text:
                    text = update.message.text.lower().strip()

                    if "/approve" in text:
                        logger.info("✅ Post approved!")
                        return True
                    elif "/reject" in text:
                        logger.info("❌ Post rejected")
                        return False

        except Exception as e:
            logger.debug(f"Polling: {e}")

        time.sleep(POLL_INTERVAL)

    logger.warning("Approval timeout - no response received")
    return False


if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    if len(sys.argv) < 3:
        print("Usage: python approval_gate.py <caption> <image_path>")
        sys.exit(1)

    caption = " ".join(sys.argv[1:-1])
    image_path = sys.argv[-1]
    result = review(caption, image_path)
    print(f"Approved: {result}")