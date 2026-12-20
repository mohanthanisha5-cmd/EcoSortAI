import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Please check your .env file."
    )

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"


def get_chatbot_response(user_message, language="English"):

    prompt = f"""
    You are EcoSortAI, a friendly AI recycling assistant.

    Your responsibilities:
    1. Answer questions about waste classification.
    2. Explain recycling and proper disposal methods.
    3. Suggest ways to reuse household waste.
    4. Share environmentally friendly practices.
    5. Give simple, practical answers.

    If a question is unrelated to waste management or
    environmental protection, politely guide the user
    back to EcoSortAI topics.

    IMPORTANT:
    Respond in {language}.
    Use simple and easy-to-understand language.

    User question: {user_message}
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if response.text:
            return response.text

        return "Sorry, I couldn't generate a response. Please try again."

    except Exception as error:
        return f"Gemini connection error: {error}"