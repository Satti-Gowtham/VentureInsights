import logging
import argparse
from src.ingest.rss import RSSIngestor
from src.ingest.github import GitHubTrendingIngestor
from src.process.normalize import validate_and_clean_data
from src.embed.embedder import TextEmbedder
from src.store.vector_store import VectorStore
from src.analysis.cluster import Clusterer
from src.analysis.summarize import TrendSummarizer
from src.config import config
import json
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_ingestion():
    logger.info("Starting ingestion...")
    all_data = []

    # RSS Feeds
    rss_feeds = [
        "https://techcrunch.com/feed/",
        "https://news.ycombinator.com/rss",
        "https://www.theverge.com/rss/index.xml"
    ]
    rss_ingestor = RSSIngestor(rss_feeds)
    rss_data = rss_ingestor.fetch()
    all_data.extend(rss_ingestor.normalize(rss_data))
    logger.info(f"Ingested {len(rss_data)} RSS items.")

    # GitHub Trending
    github_ingestor = GitHubTrendingIngestor(['python', 'typescript', 'javascript', 'go', 'rust', 'ai'])
    github_data = github_ingestor.fetch()
    all_data.extend(github_ingestor.normalize(github_data))
    logger.info(f"Ingested {len(github_data)} GitHub items.")

    # Validate and Clean
    cleaned_data = validate_and_clean_data(all_data)
    logger.info(f"Total valid items: {len(cleaned_data)}")
    return cleaned_data

def run_pipeline():
    # 1. Ingest
    data = run_ingestion()
    if not data:
        logger.warning("No data ingested. Exiting.")
        return

    # 2. Embed
    logger.info("Generating embeddings...")
    embedder = TextEmbedder()
    texts_to_embed = [f"{item['title']} {item['summary']}" for item in data]
    embeddings = embedder.embed(texts_to_embed)

    # 3. Store
    logger.info("Storing in Vector DB...")
    store = VectorStore()
    
    # Prepare IDs and Metadata
    ids = []
    for item in data:
        # robust ID generation
        unique_str = f"{item['source']}_{item['url']}"
        ids.append(hashlib.md5(unique_str.encode()).hexdigest())

    # Ensure metadata is flat and string/int/float only for Chroma
    metadatas = []
    for item in data:
        meta = {
            "title": item['title'][:1000],
            "summary": item['summary'][:4000],
            "url": item['url'],
            "source": item['source'],
            "date": str(item['date']),
            "full_content": item.get('full_content', '')[:20000] # Truncate to avoid Chroma limits
        }
        metadatas.append(meta)

    store.add_documents(
        documents=texts_to_embed,
        metadatas=metadatas,
        ids=ids,
        embeddings=embeddings
    )
    logger.info("Storage complete.")

    # 4. Cluster
    logger.info("Clustering trends...")
    # Retrieve all for clustering (or just use the ones we just added if we want incremental, but clustering works best on batch)
    all_content = store.get_all_embeddings()
    if len(all_content['embeddings']) == 0:
        logger.warning("No embeddings found in store.")
        return

    clusterer = Clusterer(min_cluster_size=3)
    clusters = clusterer.cluster(all_content['embeddings'])
    logger.info(f"Found {len(clusters)} clusters (including noise).")

    # 5. Summarize
    logger.info("Summarizing top trends...")
    summarizer = TrendSummarizer()
    trend_reports = []

    for cluster_id, indices in clusters.items():
        if cluster_id == -1:
            continue # Skip noise
        
        # Get items for this cluster
        cluster_items = []
        for idx in indices:
            meta = all_content['metadatas'][idx]
            item = {
                "title": meta.get('title', ''),
                "summary": meta.get('summary', ''),
                "url": meta.get('url', ''),
                "full_content": meta.get('full_content', '')
            }
            cluster_items.append(item)
            
        summary = summarizer.summarize_cluster(cluster_items)
        summary['cluster_id'] = int(cluster_id)
        summary['signal_count'] = len(indices)
        summary['example_urls'] = [item['url'] for item in cluster_items[:3]]
        trend_reports.append(summary)

    # Save reports
    with open("data/trend_reports.json", "w") as f:
        json.dump(trend_reports, f, indent=2)
    
    logger.info(f"Pipeline complete. Saved {len(trend_reports)} trend reports to data/trend_reports.json")

if __name__ == "__main__":
    run_pipeline()
