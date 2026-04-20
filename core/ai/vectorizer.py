from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class SearchEngine:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.matrix = None
        self.chunks = []

    def fit(self, chunks_data):
        """
        Build the search index from chunks.
        """
        if not chunks_data:
            return
        
        self.chunks = chunks_data
        texts = [c['text'] for c in chunks_data]
        self.matrix = self.vectorizer.fit_transform(texts)

    def search(self, query, top_k=3):
        """
        Search for top_k most relevant chunks using cosine similarity.
        """
        if self.matrix is None or not self.chunks:
            return []

        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.matrix).flatten()
        
        # Get indices of top results
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0: # Only return results with some match
                results.append({
                    "chunk": self.chunks[idx],
                    "score": round(float(similarities[idx]) * 100, 2)
                })
        
        return results
