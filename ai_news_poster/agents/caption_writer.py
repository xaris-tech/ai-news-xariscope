import logging
from groq import Groq
from config import config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert AI technology writer. Write a compelling Facebook caption for an AI news story.

## FORMAT:

**HEADLINE** (1 line, catchy, with relevant emoji - use **bold** formatting)

Body (2-3 sentences explaining the news)

What can this AI actually do now?
- [Bullet 1 - concrete capability]
- [Bullet 2 - concrete capability]
- [Bullet 3 - concrete capability]

In the next 6-12 months, we can expect?
- [Bullet 1 - prediction/impact]
- [Bullet 2 - prediction/impact]
- [Bullet 3 - prediction/impact]

End with a question or CTA (1 sentence)

Add 5-8 relevant hashtags

## RULES:
- Be specific, not vague
- Short punchy sentences
- Conversational tone
- Total length: 150-250 words

## Output:
Return ONLY the caption, no labels or explanation."""


def get_client():
    if config.GROQ_API_KEY:
        return Groq(api_key=config.GROQ_API_KEY)
    return None


def write(story: dict, max_retries: int = 3) -> str | None:
    """Generate Facebook caption using Groq API."""
    if not story:
        logger.warning("No story provided to caption writer")
        return None

    client = get_client()
    if not client:
        logger.error("No Groq API key configured")
        return None

    title = story.get("title", "")
    summary = story.get("summary", "")

    user_prompt = f"Write a Facebook caption for this AI news story:\n\nTitle: {title}\n\nSummary: {summary}"

    for attempt in range(max_retries):
        try:
            logger.info(f"Generating caption (attempt {attempt + 1}/{max_retries})")
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.8,
                max_tokens=1000
            )
            caption = response.choices[0].message.content.strip()
            logger.info(f"Caption generated: {caption[:100]}...")
            return caption

        except Exception as e:
            logger.error(f"API error: {e}")
            if attempt < max_retries - 1:
                continue

    return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_story = {"title": "AI Model Breaks Records", "summary": "New model achieves state-of-the-art results"}
    caption = write(test_story)
    print(f"Caption: {caption}")