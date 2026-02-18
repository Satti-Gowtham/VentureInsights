import numpy as np
from sklearn.cluster import KMeans
from typing import List, Dict, Any
from src.config import config

if config.HAS_HDBSCAN:
    try:
        import hdbscan
    except ImportError:
        config.HAS_HDBSCAN = False
        print("Failed to import hdbscan in cluster.py despite config saying True.")

class Clusterer:
    def __init__(self, min_cluster_size: int = 3):
        self.min_cluster_size = min_cluster_size

    def cluster(self, embeddings: List[List[float]]) -> Dict[int, List[int]]:
        """
        Clusters embeddings and returns a mapping of cluster_id -> list of indices.
        Cluster ID -1 indicates noise.
        """
        if len(embeddings) == 0:
            return {}
            
        data = np.array(embeddings)
        num_samples = len(data)
        
        if num_samples < self.min_cluster_size:
             # Not enough data to cluster
             return {-1: list(range(num_samples))}

        labels = []
        if config.HAS_HDBSCAN:
            try:
                # Optimized params for breaking up giant clusters
                clusterer = hdbscan.HDBSCAN(
                    min_cluster_size=self.min_cluster_size,
                    min_samples=2, # Lower min_samples makes it more sensitive to small deviations
                    cluster_selection_method='leaf', # Forces smaller leaf clusters instead of the most stable root
                    metric='euclidean'
                )
                print(f"Running HDBSCAN with min_cluster_size={self.min_cluster_size}, min_samples=2, method='leaf'...")
                labels = clusterer.fit_predict(data)
                n_clusters_found = len(set(labels)) - (1 if -1 in labels else 0)
                print(f"HDBSCAN found {n_clusters_found} clusters.")
            except Exception as e:
                print(f"HDBSCAN failed: {e}. Fallback to KMeans.")
                config.HAS_HDBSCAN = False # Fallback

        if not config.HAS_HDBSCAN:
            # Fallback to KMeans
            # Heuristic: sqrt(n/2) or just n/min_size
            n_clusters = max(1, num_samples // self.min_cluster_size)
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(data)
            
        clusters = {}
        for idx, label in enumerate(labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(idx)
            
        return clusters
