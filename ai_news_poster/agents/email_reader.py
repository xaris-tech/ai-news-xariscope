from datetime import datetime, timedelta
import feedparser
from config import config
import logging

logger = logging.getLogger(__name__)


def fetch(feeds: list[str] | None = None, hours_back: int = 24) -> list[dict]:
    """
    Fetch stories from RSS feeds, return stories from last 24 hours.
    """
    if feeds is None:
        feeds = config.NEWS_RSS_FEEDS

    all_stories = []
    seen_links = set()
    cutoff = datetime.now() - timedelta(hours=hours_back)

    for feed_url in feeds:
        try:
            logger.info(f"Fetching feed: {feed_url}")
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                try:
                    published = parse_date(entry.get("published", ""))
                    if published and published < cutoff:
                        continue

                    link = entry.get("link", "")
                    if link in seen_links:
                        continue
                    seen_links.add(link)

                    story = {
                        "title": entry.get("title", "").strip(),
                        "summary": entry.get("summary", "").strip()[:500],
                        "link": link,
                        "published": entry.get("published", "")
                    }
                    if story["title"]:
                        all_stories.append(story)
                        logger.debug(f"Added: {story['title'][:50]}...")

                except Exception as e:
                    logger.warning(f"Error parsing entry: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error fetching feed {feed_url}: {e}")

    logger.info(f"Total stories fetched: {len(all_stories)}")
    return all_stories


def parse_date(date_str: str) -> datetime | None:
    """Parse various date formats."""
    if not date_str:
        return None

    formats = [
        "%a, %d %b %Y %H:%M:%S %z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except ValueError:
            continue

    return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    stories = fetch()
    print(f"Found {len(stories)} stories")
    for s in stories[:3]:
        print(f"- {s['title']}")