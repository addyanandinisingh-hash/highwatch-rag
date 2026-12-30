
from app.embedding.embedder import Embedder

embedder = Embedder()

texts = [
    "Customers may request a refund within 14 days.",
    "Employees can carry forward up to 10 earned leaves.",
    "Lost laptops must be reported to the IT helpdesk."
]

embeddings = embedder.generate_embeddings(texts)

print("\nEmbedding results")
print("-----------------------------")

print("Number of texts:", len(texts))
print("Embedding shape:", embeddings.shape)
print("Vector dimensions:", embeddings.shape[1])

query = "How long do customers have to request a refund?"

query_vector = embedder.generate_query_embedding(query)

print("\nQuery embedding shape:", query_vector.shape)
print("Embedding test successful!")
