from groq import Groq
from typing import List, Dict, Any
from src.config import config
import os
import json

class TrendSummarizer:
    def __init__(self):
        api_key = config.GROQ_API_KEY
        if api_key:
            self.client = Groq(api_key=api_key)
            self.model_name = "llama-3.3-70b-versatile" # Latest supported model
        else:
            self.client = None
            print("Warning: GROQ_API_KEY not found. Summarization will be disabled.")

    def summarize_cluster(self, cluster_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generates a summary for a cluster of items using Groq.
        """
        if not self.client or not cluster_items:
            return {"title": "Cluster Summary", "summary": "No AI summary available."}

        # Prepare context (limit to top 10 relevant items to fit context window)
        # Llama 3.3 has 128k context, so we can include significant content.
        items_to_summarize = cluster_items[:10]
        context_str = ""
        for i, item in enumerate(items_to_summarize):
            content = item.get('full_content', '')
            if not content or len(content) < 50: # If full content is empty or too short, use summary
                content = item.get('summary', '')
            
            # Truncate content to avoid excessive length (e.g. 5000 chars per item)
            content = content[:5000] + "..." if len(content) > 5000 else content

            context_str += f"{i+1}. Title: {item.get('title', '')}\n   Content: {content}\n   URL: {item.get('url', '')}\n\n"
        
        prompt = f"""
        You are a venture capital analyst. Analyze the following group of related news/trends and generate a concise trend report.
        The input signals contain full article text or READMEs. Use this deep context to identify specific insights.
        
        Input Signals:
        {context_str}
        
        Output Format (valid JSON only, no markdown):
        {{
            "title": "Short Trend Title",
            "summary": "2-3 sentence summary of the emerging trend.",
            "key_takeaways": ["Point 1", "Point 2"],
            "audience": "Target audience (e.g., VCs, Developers)",
            "score": 8
        }}
        """
        
        import time
        import random

        max_retries = 5
        base_delay = 5.0 # Seconds

        for attempt in range(max_retries):
            try:
                chat_completion = self.client.chat.completions.create(
                    messages=[
                        {
                            "role": "user",
                            "content": prompt,
                        }
                    ],
                    model=self.model_name,
                    response_format={"type": "json_object"}, # Ensure JSON output
                )
                text = chat_completion.choices[0].message.content
                return json.loads(text)
            except Exception as e:
                error_msg = str(e).lower()
                if "429" in error_msg or "rate limit" in error_msg:
                    delay = (base_delay * (2 ** attempt)) + random.uniform(0, 1) # Exponential backoff with jitter
                    print(f"Rate limited (attempt {attempt + 1}/{max_retries}). Retrying in {delay:.2f} seconds...")
                    time.sleep(delay)
                else:
                    print(f"Error generating summary: {e}")
                    return {"title": "Error", "summary": "Failed to generate summary.", "error": str(e)}
        
        return {"title": "Error", "summary": "Failed to generate summary after max retries.", "error": "Rate limit exceeded"}
