from sentence_transformers import SentenceTransformer
from typing import List

class TextEmbedder:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        # This will download the model if not present
        self.model = SentenceTransformer(model_name, device='cpu')

    def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Embeds a list of texts into vector representations.
        """
        if not texts:
            return []
        
        # Convert to embeddings
        embeddings = self.model.encode(texts)
        return embeddings.tolist()
