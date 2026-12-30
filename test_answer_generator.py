from app.answer_generator import AnswerGenerator

generator = AnswerGenerator()

question = "What is the refund policy?"

retrieved_chunks = [
    {
        "file_name": "Refund_Policy.pdf",
        "doc_id": "refund_policy",
        "text": "The current refund policy allows refunds within 14 days. Version 2.0, effective 1 April 2026."
    }
]

result = generator.generate_answer(question, retrieved_chunks)

print("\nANSWER:")
print(result["answer"])

print("\nSOURCES:")
for source in result["sources"]:
    print("-", source)