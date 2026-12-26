from gemini_service import generate_answer

question = "What is Python?"
context = "Python is a high-level programming language."

answer = generate_answer(question, context)

print("\nGemini Response:")
print(answer)