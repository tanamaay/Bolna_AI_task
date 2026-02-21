import asyncio
import aiohttp
import feedparser
import re
import html
from datetime import datetime

# Add multiple providers easily
STATUS_FEEDS = {
    "OpenAI": "https://status.openai.com/history.rss"
}

# Track processed entries
seen_entries = set()

# Store caching headers per provider
feed_cache = {}


def clean_html(raw_html):
    text = html.unescape(raw_html)
    clean_text = re.sub(r'<.*?>', '', text)
    return clean_text.strip()


async def fetch_feed(session, provider_name, url):
    headers = {}

    # Add caching headers if available
    if provider_name in feed_cache:
        if feed_cache[provider_name].get("etag"):
            headers["If-None-Match"] = feed_cache[provider_name]["etag"]
        if feed_cache[provider_name].get("modified"):
            headers["If-Modified-Since"] = feed_cache[provider_name]["modified"]

    async with session.get(url, headers=headers) as response:
        # 304 = Not Modified (No new updates)
        if response.status == 304:
            return None

        text = await response.text()

        # Save caching headers
        feed_cache[provider_name] = {
            "etag": response.headers.get("ETag"),
            "modified": response.headers.get("Last-Modified"),
        }

        return text


async def process_feed(provider_name, feed_data):
    feed = feedparser.parse(feed_data)

    for entry in feed.entries:
        unique_id = entry.get("id") or entry.get("link")

        if unique_id not in seen_entries:
            seen_entries.add(unique_id)

            clean_status = clean_html(entry.summary)

            print(f"\n[{datetime.utcnow()}]")
            print(f"Provider: {provider_name}")
            print(f"Product: {entry.title}")
            print(f"Status: {clean_status}")
            print("-" * 60)


async def monitor():
    async with aiohttp.ClientSession() as session:
        while True:
            tasks = []

            for name, url in STATUS_FEEDS.items():
                tasks.append(fetch_feed(session, name, url))

            results = await asyncio.gather(*tasks)

            for (provider_name, _), feed_data in zip(STATUS_FEEDS.items(), results):
                if feed_data:
                    await process_feed(provider_name, feed_data)

            # RSS-friendly interval (not aggressive polling)
            await asyncio.sleep(60)


if __name__ == "__main__":
    print("Starting OpenAI Status Monitor...\n")
    asyncio.run(monitor())