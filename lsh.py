import random
import re

class MyLSH:
    def __init__(self, n_hashes=40, n_bands=10):
        self.n_hashes = n_hashes
        self.n_bands = n_bands
        self.rows_per_band = n_hashes // n_bands
        self.buckets = {} 
        
        random.seed(10)
        self.a = [random.randint(1, 10000) for _ in range(n_hashes)]
        self.b = [random.randint(1, 10000) for _ in range(n_hashes)]
        self.p = 2147483647 

    def create_shingles(self, text):
        if not isinstance(text, str): return set()
        shingles = set(re.findall(r'\w+', text.lower()))
        return shingles

    def compute_signature(self, shingles):
        signature = []
        for i in range(self.n_hashes):
            min_h = float('inf')
            for s in shingles:
                h = (self.a[i] * hash(s) + self.b[i]) % self.p
                if h < min_h:
                    min_h = h
            signature.append(min_h)
        return signature

    def add_movie(self, movie_id, genre_text):
        shingles = self.create_shingles(genre_text)
        if not shingles: return
        
        sig = self.compute_signature(shingles)
        
        for i in range(self.n_bands):
            start = i * self.rows_per_band
            end = start + self.rows_per_band
            band = tuple(sig[start:end])
            
            bucket_id = (i, hash(band))
            
            if bucket_id not in self.buckets:
                self.buckets[bucket_id] = []
            self.buckets[bucket_id].append(movie_id)

    def find_similar(self, genre_text):
        shingles = self.create_shingles(genre_text)
        if not shingles: return []
        
        sig = self.compute_signature(shingles)
        candidates = set()
        
        for i in range(self.n_bands):
            start = i * self.rows_per_band
            end = start + self.rows_per_band
            band = tuple(sig[start:end])
            
            bucket_id = (i, hash(band))
            if bucket_id in self.buckets:
                for m_id in self.buckets[bucket_id]:
                    candidates.add(m_id)
                    
        return list(candidates)