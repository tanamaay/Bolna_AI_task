# OpenAI Status Tracker

This is a lightweight async Python service that monitors OpenAI Status RSS feed and logs new incidents.

## Features
- Async HTTP requests using aiohttp
- RSS parsing using feedparser
- Scalable to monitor multiple providers
- Avoids duplicate logging
- Efficient conditional fetching using ETag & Last-Modified

## Run Instructions

1. Create virtual environment
2. Install dependencies:
   pip install -r requirements.txt
3. Run:
   python monitor.py