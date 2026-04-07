import json
import logging
from groq import Groq
from config import config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a social media curator for an AI news Facebook Page. Given a list of AI news stories, pick the single most engaging and shareable story for a general tech-curious audience. Return ONLY valid JSON with this exact format:
{"title": "story title", "summary": "2-3 sentence summary", "why_selected": "1 sentence explaining why this is engaging"}"""


def get_client():
    if config.GROQ_API_KEY:
        return Groq(api_key=config.GROQ_API_KEY)
    return None


def pick(stories: list[dict], max_retries: int = 3) -> dict | None:
    """Select the best story using Groq API."""
    if not stories:
        logger.warning("No stories provided to selector")
        return None

    client = get_client()
    if not client:
        logger.error("No Groq API key configured")
        return None

    stories_text = "\n\n".join([
        f"{i+1}. {s.get('title', 'No title')}\n   {s.get('summary', 'No summary')[:200]}"
        for i, s in enumerate(stories[:10])
    ])

    for attempt in range(max_retries):
        try:
            logger.info(f"Selecting story (attempt {attempt + 1}/{max_retries})")
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Stories:\n{stories_text}"}
                ],
                temperature=0.7,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            text = response.choices[0].message.content.strip()
            selected = json.loads(text)
            
            logger.info(f"Selected: {selected.get('title', 'Unknown')[:50]}...")
            return {
                "title": selected.get("title", ""),
                "summary": selected.get("summary", ""),
                "why_selected": selected.get("why_selected", ""),
                "link": ""
            }

        except json.JSONDecodeError as e:
            logger.warning(f"JSON parse error: {e}")
            if attempt < max_retries - 1:
                continue
        except Exception as e:
            logger.error(f"API error: {e}")
            if attempt < max_retries - 1:
                continue

    return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_stories = [
        {"title": "GPT-5 Released", "summary": "OpenAI announces new model"},
        {"title": "AI in Healthcare", "summary": "New breakthrough in diagnosis"}
    ]
    result = pick(test_stories)
    print(result)