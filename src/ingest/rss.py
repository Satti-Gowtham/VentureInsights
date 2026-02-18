import feedparser
from typing import List, Dict, Any
from datetime import datetime
from src.ingest.base import Ingestor
import trafilatura

class RSSIngestor(Ingestor):
    def __init__(self, feed_urls: List[str]):
        self.feed_urls = feed_urls

    def fetch(self) -> List[Dict[str, Any]]:
        all_entries = []
        for url in self.feed_urls:
            try:
                feed = feedparser.parse(url)
                if feed.bozo:
                    print(f"Warning: Error parsing feed {url}: {feed.bozo_exception}")
                    continue
                
                # Add source URL to each entry for normalization
                for entry in feed.entries:
                    entry['source_url'] = url
                    all_entries.append(entry)
            except Exception as e:
                print(f"Error fetching feed {url}: {e}")
        return all_entries

    def normalize(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        normalized_data = []
        for entry in data:
            try:
                # Handle different date formats or missing dates
                published = entry.get('published', entry.get('updated', datetime.now().isoformat()))
                
                # Extract full content
                full_content = ""
                item_url = entry.get('link', '')
                if item_url: # Only try to fetch if a link exists
                    try:
                        import requests
                        from src.config import config
                        headers = {"User-Agent": config.USER_AGENT}
                        response = requests.get(item_url, headers=headers, timeout=10)
                        if response.status_code == 200:
                            full_content = trafilatura.extract(response.text) or ""
                    except Exception as e:
                        print(f"Failed to extract content for {item_url}: {e}")

                item = {
                    'title': entry.get('title', 'No Title'),
                    'summary': entry.get('summary', entry.get('description', '')),
                    'url': item_url,
                    'date': published, # Keep as string for now, could parse to datetime
                    'source': entry.get('source_url', 'RSS Feed'),
                    'full_content': full_content, # Add extracted full content
                    'original_data': entry # Keep original data for debugging if needed
                }
                normalized_data.append(item)
            except Exception as e:
                print(f"Error normalizing entry: {e}")
        return normalized_data
