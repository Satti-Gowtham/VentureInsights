from typing import List, Dict, Any
import re
from bs4 import BeautifulSoup

def clean_text(text: str) -> str:
    """Removes HTML tags and extra whitespace."""
    if not text:
        return ""
    try:
        soup = BeautifulSoup(text, "html.parser")
        text = soup.get_text(separator=" ")
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    except Exception:
        return text

def validate_and_clean_data(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Validates the schema and cleans text fields.
    Required fields: title, url, source
    """
    cleaned_data = []
    for item in data:
        if not item.get('title') or not item.get('url'):
            continue
        
        item['title'] = clean_text(item.get('title', ''))
        item['summary'] = clean_text(item.get('summary', ''))
        
        # Ensure date is present (optional: parse to datetime here)
        if 'date' not in item:
            item['date'] = ""
            
        cleaned_data.append(item)
    return cleaned_data
