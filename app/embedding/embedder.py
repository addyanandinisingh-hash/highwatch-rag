
from sentence_transformers import SentenceTransformer
import numpy as np


class Embedder:

    def __init__(self, model_name="all-MiniLM-L6-v2"):

        print("Loading embedding model...")

        self.model = SentenceTransformer(model_name)

        print("Embedding model loaded successfully!")

    def generate_embeddings(self, texts):

        if not texts:
            return np.empty((0, 384), dtype="float32")

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return embeddings.astype("float32")

    def generate_query_embedding(self, query):

        embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding.astype("float32")
