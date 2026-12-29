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

# Start a chat session so Gemini remembers the conversation
chat = client.chats.create(model="gemini-3.5-flash-lite")

print("========== GEMINI AI CHATBOT ==========")
print("Type your message below. Type 'exit' or 'quit' to stop.\n")

while True:
    user_input = input("You: ").strip()

    if user_input.lower() in ["exit", "quit"]:
        print("Gemini: Catch you later!")
        break

    if not user_input:
        continue

    response = chat.send_message(user_input)
    print(f"\nGemini: {response.text}\n")