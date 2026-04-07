import logging
import sys
import argparse
from datetime import datetime
from pathlib import Path

from config import config
from agents import email_reader, story_selector, visual_creator, caption_writer, approval_gate, fb_poster

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
    encoding="utf-8"
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-approval", action="store_true", help="Skip Telegram approval and post directly")
    parser.add_argument("--auto-post", action="store_true", help="Same as --skip-approval")
    args = parser.parse_args()
    logger.info("=" * 50)
    logger.info("AI News Poster Pipeline Started")
    logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)

    try:
        config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return

    logger.info("[1/6] Fetching newsletter stories...")
    stories = email_reader.fetch()
    if not stories:
        logger.warning("No new stories found in the last 24 hours. Exiting.")
        return

    logger.info(f"Found {len(stories)} stories. Selecting best story...")
    story = story_selector.pick(stories)
    if not story:
        logger.error("Failed to select a story. Exiting.")
        return

    logger.info(f"Selected: {story.get('title', 'Unknown')[:60]}...")
    logger.info("[2/6] Generating visual for post...")

    image_path = visual_creator.generate(story)
    if not image_path:
        logger.warning("Failed to generate image, continuing with text-only post...")

    if image_path:
        logger.info(f"Image saved: {image_path}")
    logger.info("[3/6] Writing caption...")

    caption = caption_writer.write(story)
    if not caption:
        logger.error("Failed to generate caption. Exiting.")
        return

    logger.info(f"Caption: {caption[:100]}...")

    if args.skip_approval or args.auto_post:
        logger.info("[4/6] Skipping approval (--skip-approval flag)...")
        approved = True
    elif config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID:
        logger.info("[4/6] Sending to Telegram for approval...")
        approved = approval_gate.review(caption, image_path)
    else:
        logger.info("[4/6] Telegram not configured, auto-approving...")
        approved = True

    if approved:
        logger.info("Post approved! Publishing to Facebook...")
        logger.info("[5/6] Posting to Facebook Page...")

        post_url = fb_poster.post(caption, image_path)
        if post_url:
            logger.info(f"SUCCESS! Post live at: {post_url}")
        else:
            logger.error("Failed to post to Facebook.")
            fb_poster.log_skipped(caption, "fb_post_failed")
    else:
        logger.warning("Post rejected or timed out. Skipping.")
        fb_poster.log_skipped(caption, "rejected_or_timeout")

    logger.info("=" * 50)
    logger.info("Pipeline completed")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()