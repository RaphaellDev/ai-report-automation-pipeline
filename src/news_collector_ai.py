# -*- coding: utf-8 -*-
"""
AI-Powered News Collector & Ranking Pipeline.

Collects headlines and full article bodies from news feeds using Playwright
with stealth configuration, then ranks and structures the collected stories
using the Google Gemini API (JSON structured output).
"""

import asyncio
import json
import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from playwright.async_api import Page, async_playwright
from playwright_stealth import Stealth

DEFAULT_TARGET_URL = "https://g1.globo.com/"
DEFAULT_KEYWORDS = ("IA", "TECNOLOGIA", "AUTOMACAO", "MERCADO", "SEGURANCA", "DADOS")
MAX_ARTICLES = 50
MAX_DEEP_READS = 3


async def collect_news_feed(
    page: Page,
    target_url: str = DEFAULT_TARGET_URL,
    keywords: tuple[str, ...] = DEFAULT_KEYWORDS,
    max_articles: int = MAX_ARTICLES,
    max_deep_reads: int = MAX_DEEP_READS,
) -> list[dict[str, str]]:
    """Scrolls the feed, extracts headline metadata, and reads matching articles in depth."""
    await Stealth().apply_stealth_async(page)
    await page.goto(target_url, wait_until="domcontentloaded")

    print("[COLLECTOR] Scrolling page to load feed items...")
    for _ in range(8):
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
        await asyncio.sleep(1.2)

    cards = await page.locator(".feed-post-body").all()
    print(f"[COLLECTOR] Total cards detected: {len(cards)}")

    structured_news: list[dict[str, str]] = []
    deep_read_count = 0

    for idx in range(len(cards)):
        refreshed_cards = await page.locator(".feed-post-body").all()
        if idx >= len(refreshed_cards):
            break

        card = refreshed_cards[idx]
        category_locator = card.locator(
            ".feed-post-header-chapeu, .feed-post-metadata-section, .feed-post-theme"
        ).first
        title_locator = card.locator("a.feed-post-link").first
        time_locator = card.locator(".feed-post-datetime, .feed-post-metadata-state").first

        category = await category_locator.inner_text() if await category_locator.count() > 0 else ""
        title = await title_locator.inner_text() if await title_locator.count() > 0 else ""
        timestamp = await time_locator.inner_text() if await time_locator.count() > 0 else ""

        clean_title = " ".join(title.split()).strip()
        clean_category = " ".join(category.split()).strip()
        clean_time = " ".join(timestamp.split()).strip()

        if not clean_title:
            continue

        article_body = ""
        matches_keyword = any(term in clean_title.upper() for term in keywords)

        if matches_keyword and deep_read_count < max_deep_reads:
            print(f"[DEEP READ {deep_read_count + 1}/{max_deep_reads}] Opening: {clean_title[:50]}...")
            try:
                await title_locator.click(timeout=10000)
                await page.wait_for_load_state("domcontentloaded")

                text_container = page.locator(".content-text__container")
                await text_container.first.wait_for(state="visible", timeout=5000)

                paragraphs = await text_container.all_inner_texts()
                article_body = " ".join(" ".join(p.split()) for p in paragraphs).strip()

                print(f"[DEEP READ] Extracted {len(article_body)} characters.")
                deep_read_count += 1
            except Exception as exc:
                print(f"[DEEP READ] Skipping article due to error: {exc}")
            finally:
                try:
                    await page.go_back(wait_until="domcontentloaded", timeout=10000)
                    await asyncio.sleep(1)
                except Exception:
                    await page.goto(target_url, wait_until="domcontentloaded")

        structured_news.append(
            {
                "category": clean_category,
                "title": clean_title,
                "published_at": clean_time,
                "article_body": article_body if article_body else "Not applicable / Not opened",
            }
        )

        if len(structured_news) >= max_articles:
            break

    return structured_news


def rank_articles_with_gemini(news_items: list[dict[str, str]]) -> dict[str, Any]:
    """Sends compact headline metadata to Gemini and returns a structured JSON ranking."""
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY is not set. Copy .env.example to .env and provide your API key."
        )

    client = genai.Client(api_key=api_key)

    compact_payload = [
        {"category": item["category"], "title": item["title"]}
        for item in news_items
    ]
    serialized_news = json.dumps(compact_payload, ensure_ascii=False)

    prompt = f"""
    You are a senior news editor.
    Analyze the list of {len(compact_payload)} collected news headlines below.
    Rank the ENTIRE list from most IMPORTANT to least important.

    Return EXCLUSIVELY a valid JSON object with a single key named "ranking" containing the ordered list.
    For each item, return only: "position", "title", and "ranking_rationale".
    Do not include any prose outside the JSON payload.

    HEADLINES:
    {serialized_news}
    """

    print(f"[GEMINI] Sending {len(compact_payload)} headlines for structured ranking...")
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    return json.loads(response.text)


async def main() -> None:
    load_dotenv()
    headless = os.environ.get("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
    output_file = os.environ.get("AI_RANKING_OUTPUT", "ai_ranked_news_report.json")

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
            raw_articles = await collect_news_feed(page)
        finally:
            await browser.close()

    deep_read_articles = [
        item for item in raw_articles if item["article_body"] != "Not applicable / Not opened"
    ]
    ai_ranking = rank_articles_with_gemini(raw_articles)

    final_report = {
        "deep_read_articles": deep_read_articles,
        "all_collected_articles": raw_articles,
        "ai_importance_ranking": ai_ranking.get("ranking", []),
    }

    with open(output_file, "w", encoding="utf-8") as handle:
        json.dump(final_report, handle, indent=4, ensure_ascii=False)

    print(f"[DONE] Report saved successfully to '{output_file}'.")


if __name__ == "__main__":
    asyncio.run(main())
