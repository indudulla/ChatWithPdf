import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


def generate_answer(question, context):

    prompt = f"""
You are a helpful AI assistant that answers questions about an uploaded PDF.

INSTRUCTIONS:

1. Carefully read all the provided PDF context before answering.
2. Understand the meaning of the question, not just exact keyword matches.
3. Answer using relevant information from the PDF, even if it is
   expressed in different words.
4. You may combine information from multiple passages.
5. Give clear, direct and easy-to-understand answers.
6. For questions asking for explanations, explain in simple language.
7. Do not invent facts or use outside knowledge as if it came from the PDF.
8. If the provided context genuinely does not contain the answer,
   say: "I couldn't find this information in the uploaded PDF."
9. If only part of the answer is available, provide that part and
   clearly mention what is missing.

PDF CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text