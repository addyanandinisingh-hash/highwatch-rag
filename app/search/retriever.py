
class Retriever:

    def __init__(self, embedder, vector_store):
        self.embedder = embedder
        self.vector_store = vector_store

    def retrieve(
        self,
        question,
        top_k=5,
        allowed_access_levels=("standard",)
    ):

        if not question or not question.strip():
            return []

        # Convert the user's question into an embedding.
        query_embedding = self.embedder.generate_query_embedding(
            question
        )

        # Find the most relevant document chunks.
        results = self.vector_store.search(
            query_embedding,
            top_k=top_k,
            allowed_access_levels=allowed_access_levels
        )

        return results
