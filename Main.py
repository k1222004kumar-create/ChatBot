import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send first message
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Hello Gemini! Introduce yourself."
)

# Display response
print("========== GEMINI AI CHATBOT ==========")
print(response.text)