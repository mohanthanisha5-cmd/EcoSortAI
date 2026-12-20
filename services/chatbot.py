
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_NAME = "gemini-3.8-flash"


def get_api_key():
    key = os.getenv("GEMINI_API_KEY")

    if not key:
        try:
            key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            key = None

    return key


def get_chatbot_response(user_message, language="English"):

    api_key = get_api_key()

    if not api_key:
        return "Gemini API key is missing. Please configure GEMINI_API_KEY in Streamlit Secrets."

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
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if response.text:
            return response.text

        return "Sorry, I couldn't generate a response. Please try again."

    except Exception as error:
        return f"Gemini connection error: {error}"
