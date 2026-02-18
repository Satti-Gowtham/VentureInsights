import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from datetime import datetime
from src.ingest.base import Ingestor
import trafilatura

class GitHubTrendingIngestor(Ingestor):
    def __init__(self, languages: List[str] = None):
        self.languages = languages or [''] # Empty string means "all languages"

    def fetch(self) -> List[Dict[str, Any]]:
        all_repos = []
        base_url = "https://github.com/trending"
        
        for lang in self.languages:
            url = f"{base_url}/{lang}" if lang else base_url
            try:
                response = requests.get(url)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'html.parser')
                
                repos = soup.find_all('article', class_='Box-row')
                for repo in repos:
                    repo_data = self._parse_repo(repo)
                    if repo_data:
                        repo_data['language_filter'] = lang if lang else 'all'
                        
                        # Fetch README content
                        try:
                            from src.config import config
                            headers = {"User-Agent": config.USER_AGENT}
                            # Construct likely README URL to avoid scraping full repo page if possible?
                            # Actually trafilatura on the repo home page works well to get the README text.
                            response = requests.get(repo_data['url'], headers=headers, timeout=10)
                            if response.status_code == 200:
                                repo_data['readme_content'] = trafilatura.extract(response.text) or ""
                            else:
                                repo_data['readme_content'] = ""
                        except Exception as e:
                            print(f"Failed to extract README for {repo_data['url']}: {e}")
                            repo_data['readme_content'] = ""

                        all_repos.append(repo_data)
                        
            except Exception as e:
                print(f"Error fetching GitHub trending for {lang}: {e}")
                
        return all_repos

    def _parse_repo(self, repo_html) -> Dict[str, Any]:
        try:
            # Extract title (owner/repo)
            title_tag = repo_html.find('h2').find('a')
            title = title_tag.text.strip().replace('\n', '').replace(' ', '')
            url = "https://github.com" + title_tag['href']
            
            # Extract description
            desc_tag = repo_html.find('p', class_='col-9')
            description = desc_tag.text.strip() if desc_tag else "No description"
            
            # Extract language
            lang_tag = repo_html.find('span', itemprop='programmingLanguage')
            language = lang_tag.text.strip() if lang_tag else "Unknown"
            
            # Extract stars (approximate)
            stars_tag = repo_html.find('a', href=lambda x: x and x.endswith('/stargazers'))
            stars = stars_tag.text.strip().replace(',', '') if stars_tag else "0"

            return {
                'title': title,
                'description': description,
                'url': url,
                'language': language,
                'stars': stars
            }
        except Exception as e:
            print(f"Error parsing repo HTML: {e}")
            return None

    def normalize(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        normalized_data = []
        for entry in data:
            item = {
                'title': f"GitHub Trending: {entry['title']}",
                'summary': f"{entry['description']} (Language: {entry['language']}, Stars: {entry['stars']})",
                'url': entry['url'],
                'date': datetime.now().isoformat(), # Trending is "now"
                'source': 'GitHub Trending',
                'full_content': entry.get('readme_content', ''), # Deep content
                'original_data': entry
            }
            normalized_data.append(item)
        return normalized_data
