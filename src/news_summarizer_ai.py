# -*- coding: utf-8 -*-
"""
Headline Collector & Executive AI Summarizer.

Extracts current headlines using Playwright and generates a concise executive
summary highlighting the top 3 trending topics via the Google Gemini API.
"""

import asyncio
import json
import os

from dotenv import load_dotenv
from google import genai
from playwright.async_api import Page, async_playwright
from playwright_stealth import Stealth

DEFAULT_TARGET_URL = "https://g1.globo.com/"


async def scrape_headlines(page: Page, target_url: str = DEFAULT_TARGET_URL) -> list[dict[str, str]]:
    """Collects visible headline cards from the target news portal."""
    await Stealth().apply_stealth_async(page)
    await page.goto(target_url, wait_until="domcontentloaded")

    cards = await page.locator(".feed-post-body").all()
    print(f"[COLLECTOR] Found {len(cards)} cards.")

    headlines: list[dict[str, str]] = []
    for card in cards:
        category_locator = card.locator(
            ".feed-post-header-chapeu, .feed-post-metadata-section, .feed-post-theme"
        ).first
        title_locator = card.locator("a.feed-post-link").first
        time_locator = card.locator(".feed-post-datetime, .feed-post-metadata-state").first

        category = await category_locator.inner_text() if await category_locator.count() > 0 else ""
        title = await title_locator.inner_text() if await title_locator.count() > 0 else ""
        timestamp = await time_locator.inner_text() if await time_locator.count() > 0 else ""

        clean_category = " ".join(category.split()).strip()
        clean_title = " ".join(title.split()).strip()
        clean_time = " ".join(timestamp.split()).strip()

        if clean_title:
            headlines.append(
                {
                    "category": clean_category,
                    "title": clean_title,
                    "published_at": clean_time,
                }
            )

    return headlines


def summarize_with_gemini(headlines: list[dict[str, str]]) -> str:
    """Generates a bullet-point executive briefing of the top 3 topics."""
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY is not set. Copy .env.example to .env and provide your API key."
        )

    client = genai.Client(api_key=api_key)

    formatted_lines = []
    for item in headlines:
        prefix = f"[{item['category']}] " if item["category"] else ""
        formatted_lines.append(f"{prefix}{item['title']} ({item['published_at']})")
    joined_headlines = "\n".join(formatted_lines)

    prompt = f"""
    You are an AI journalism analyst.
    Below is a list of freshly extracted news headlines.
    Read all of them and produce a concise bullet-point executive summary highlighting
    the 3 most important and trending topics right now.

    EXTRACTED HEADLINES:
    {joined_headlines}
    """

    print("[GEMINI] Generating executive summary...")
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=prompt,
    )
    return response.text


async def main() -> None:
    load_dotenv()
    headless = os.environ.get("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
    output_file = os.environ.get("AI_SUMMARY_OUTPUT", "ai_news_summary.json")

    async with async_playwright() as playwright_engine:
        browser = await playwright_engine.chromium.launch(headless=headless)
        try:
            context = await browser.new_context(
                viewport={"height": 720, "width": 1280},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            )
            page = await context.new_page()
            collected_headlines = await scrape_headlines(page)
        finally:
            await browser.close()

    ai_summary = summarize_with_gemini(collected_headlines)

    payload = {
        "collected_headlines": collected_headlines,
        "ai_summary": ai_summary,
    }

    with open(output_file, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=4, ensure_ascii=False)

    print(f"[DONE] Summary saved to '{output_file}'.")


if __name__ == "__main__":
    asyncio.run(main())
