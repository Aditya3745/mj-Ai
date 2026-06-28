import math
import re
from collections import defaultdict
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger("mj.rag")

class TFIDFEngine:
    """Lightweight TF-IDF search engine optimized for low RAM."""
    
    def __init__(self):
        self.documents: Dict[int, str] = {}
        self.doc_tokens: Dict[int, List[str]] = {}
        self.vocab = set()
        self.df = defaultdict(int) # Document frequency
        self.idf: Dict[str, float] = {}
        self.tf_idf: Dict[int, Dict[str, float]] = {}
        self.next_doc_id = 1
        
    def _tokenize(self, text: str) -> List[str]:
        # Simple lowercase and alphanumeric tokenization
        return re.findall(r'\b\w+\b', text.lower())
        
    def add_document(self, text: str) -> int:
        doc_id = self.next_doc_id
        self.next_doc_id += 1
        
        self.documents[doc_id] = text
        tokens = self._tokenize(text)
        self.doc_tokens[doc_id] = tokens
        
        unique_tokens = set(tokens)
        self.vocab.update(unique_tokens)
        
        for token in unique_tokens:
            self.df[token] += 1
            
        self._recompute()
        return doc_id
        
    def _recompute(self):
        """Recompute IDF and TF-IDF scores."""
        N = len(self.documents)
        if N == 0:
            return
            
        # IDF
        for token in self.vocab:
            # Add 1 to denominator to avoid division by zero
            self.idf[token] = math.log(N / (1 + self.df[token]))
            
        # TF-IDF
        for doc_id, tokens in self.doc_tokens.items():
            token_counts = defaultdict(int)
            for token in tokens:
                token_counts[token] += 1
                
            doc_len = len(tokens)
            self.tf_idf[doc_id] = {}
            for token, count in token_counts.items():
                tf = count / doc_len
                self.tf_idf[doc_id][token] = tf * self.idf[token]
                
    def search(self, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """Search the indexed documents using cosine similarity on TF-IDF vectors."""
        if not self.documents:
            return []
            
        query_tokens = self._tokenize(query)
        query_counts = defaultdict(int)
        for token in query_tokens:
            query_counts[token] += 1
            
        # Query TF-IDF
        query_len = len(query_tokens)
        if query_len == 0:
            return []
            
        query_vector = {}
        for token, count in query_counts.items():
            if token in self.vocab:
                tf = count / query_len
                query_vector[token] = tf * self.idf[token]
                
        # Cosine similarity
        scores = []
        for doc_id, doc_vector in self.tf_idf.items():
            dot_product = sum(query_vector.get(t, 0) * doc_vector.get(t, 0) for t in query_vector)
            
            # Magnitude
            mag_query = math.sqrt(sum(v**2 for v in query_vector.values()))
            mag_doc = math.sqrt(sum(v**2 for v in doc_vector.values()))
            
            if mag_query > 0 and mag_doc > 0:
                sim = dot_product / (mag_query * mag_doc)
            else:
                sim = 0
                
            if sim > 0:
                scores.append((self.documents[doc_id], sim))
                
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

# Global singleton
search_engine = TFIDFEngine()
