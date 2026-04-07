import os
import subprocess
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config import config
import logging

logger = logging.getLogger(__name__)


def check_notebooklm_auth() -> bool:
    """Check if NotebookLM is authenticated."""
    try:
        env = os.environ.copy()
        env["NO_COLOR"] = "1"
        env["FORCE_COLOR"] = "0"
        
        result = subprocess.run(
            ["nlm", "notebook", "list"],
            capture_output=True,
            text=True,
            timeout=30,
            env=env
        )
        if result.returncode == 0 and "id" in result.stdout:
            logger.info("NotebookLM authenticated")
            return True
        return False
    except Exception as e:
        logger.warning(f"Auth check failed: {e}")
        return False


def create_infographic(story: dict) -> str | None:
    """Generate infographic using NotebookLM."""
    title = story.get("title", "AI News")
    summary = story.get("summary", "")
    
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    image_path = config.OUTPUT_DIR / "post_image.jpg"

    env = os.environ.copy()
    env["NO_COLOR"] = "1"
    env["FORCE_COLOR"] = "0"

    try:
        logger.info("Creating NotebookLM notebook...")
        
        content = f"{title}\n\n{summary}"
        
        temp_file = config.OUTPUT_DIR / "temp_source.txt"
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(content)
        
        result = subprocess.run(
            ["nlm", "notebook", "create", f"AI News: {title[:30]}"],
            capture_output=True,
            text=True,
            timeout=60,
            env=env
        )
        
        output = result.stdout + result.stderr
        import re
        id_match = re.search(r'([0-9a-f-]{36})', output)
        
        if id_match:
            notebook_id = id_match.group(1)
            logger.info(f"Created notebook: {notebook_id}")
        else:
            logger.error(f"Failed to parse notebook ID from output: {output[:200]}")
            return None
        
        logger.info("Adding source to notebook...")
        result = subprocess.run(
            ["nlm", "source", "add", notebook_id, "--file", str(temp_file), "--wait"],
            capture_output=True,
            text=True,
            timeout=120,
            env=env
        )
        
        if result.returncode != 0:
            logger.error(f"Failed to add source: {result.stderr}")
            return None
        
        logger.info("Generating infographic (this may take a minute)...")
        result = subprocess.run(
            ["nlm", "infographic", "create", notebook_id, "--style", "sketch_note", "--orientation", "portrait", "-y"],
            capture_output=True,
            text=True,
            timeout=300,
            env=env
        )
        
        if result.returncode != 0:
            logger.error(f"Failed to create infographic: {result.stderr}")
            return None
        
        logger.info("Infographic created, downloading...")
        
        result = subprocess.run(
            ["nlm", "download", "infographic", notebook_id, "--output", str(image_path)],
            capture_output=True,
            text=True,
            timeout=120,
            env=env
        )
        
        if result.returncode == 0 and image_path.exists() and image_path.stat().st_size > 5000:
            logger.info(f"Image saved: {image_path}")
            return str(image_path)
        
        logger.error(f"Download failed: {result.stderr}")
        return None
        
    except Exception as e:
        logger.error(f"NotebookLM error: {e}")
        return None
    finally:
        temp_file = config.OUTPUT_DIR / "temp_source.txt"
        if temp_file.exists():
            temp_file.unlink()


def create_text_image(story: dict) -> str | None:
    """Create a simple text-based image as fallback."""
    title = story.get("title", "AI News")
    summary = story.get("summary", "")[:80]
    
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    image_path = config.OUTPUT_DIR / "post_image.jpg"

    try:
        img = Image.new('RGB', (1080, 1350), color=(245, 236, 215))
        draw = ImageDraw.Draw(img)
        
        try:
            font_title = ImageFont.truetype("arial.ttf", 60)
            font_sub = ImageFont.truetype("arial.ttf", 30)
        except:
            font_title = ImageFont.load_default()
            font_sub = ImageFont.load_default()
        
        words = title.split()
        lines = []
        current_line = ""
        for word in words:
            if len(current_line + " " + word) < 30:
                current_line = (current_line + " " + word).strip()
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        
        y_offset = 250 - (len(lines) * 40)
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font_title)
            text_width = bbox[2] - bbox[0]
            x = (1200 - text_width) // 2
            draw.text((x, y_offset), line, fill=(255, 255, 255), font=font_title)
            y_offset += 70
        
        draw.text((600, 550), "AI News Update", fill=(100, 150, 255), font=font_sub)
        
        img.save(image_path, "JPEG", quality=95)
        logger.info(f"Text image created: {image_path}")
        return str(image_path)
        
    except Exception as e:
        logger.error(f"Text image creation failed: {e}")
        return None


def generate(story: dict) -> str | None:
    """Generate image using NotebookLM."""
    if not story:
        logger.warning("No story provided to visual creator")
        return None

    logger.info("[2/6] Generating visual for post...")
    
    if not check_notebooklm_auth():
        logger.warning("NotebookLM not authenticated. Run 'nlm login' first. Using text fallback...")
        return create_text_image(story)
    
    result = create_infographic(story)
    if result:
        return result
    
    logger.warning("NotebookLM failed, creating text fallback image...")
    return create_text_image(story)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_story = {"title": "AI Breakthrough in 2024", "summary": "New AI model announced"}
    path = generate(test_story)
    print(f"Image path: {path}")