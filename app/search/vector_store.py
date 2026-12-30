
import faiss
import numpy as np


class VectorStore:

    def __init__(self, dimension=384):
        self.dimension = dimension

        # Inner product works as cosine similarity
        # because our embeddings are normalized.
        self.index = faiss.IndexFlatIP(dimension)

        # Keep metadata in the same order as FAISS vectors.
        self.records = []

    def add_documents(self, embeddings, records):

        if len(embeddings) != len(records):
            raise ValueError(
                "Number of embeddings and records must match"
            )

        if len(embeddings) == 0:
            return

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        if embeddings.shape[1] != self.dimension:
            raise ValueError("Incorrect embedding dimension")

        self.index.add(embeddings)
        self.records.extend(records)

    def search(
        self,
        query_embedding,
        top_k=5,
        allowed_access_levels=("standard",)
    ):

        if self.index.ntotal == 0:
            return []

        query_embedding = np.asarray(
            query_embedding,
            dtype="float32"
        )

        # Search all vectors so restricted results cannot
        # crowd out standard results before access filtering.
        scores, indices = self.index.search(
            query_embedding,
            self.index.ntotal
        )

        allowed = set(allowed_access_levels)

        results = []

        for score, index_position in zip(
            scores[0],
            indices[0]
        ):

            if index_position == -1:
                continue

            record = self.records[index_position]

            if record["access_level"] not in allowed:
                continue

            result = record.copy()
            result["similarity_score"] = float(score)

            results.append(result)

            if len(results) >= top_k:
                break

        return results
