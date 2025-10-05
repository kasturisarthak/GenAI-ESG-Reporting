import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the API key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY not found in environment variables or .env file.")
    print("Please make sure you have a .env file in the same directory as this script,")
    print("and it contains GEMINI_API_KEY=\"YOUR_ACTUAL_GEMINI_API_KEY_HERE\"")
    exit()

genai.configure(api_key=API_KEY)

print("Attempting to list available Gemini models...")
try:
    for m in genai.list_models():
        if "generateContent" in m.supported_generation_methods:
            print(f"  Model Name: {m.name}, Display Name: {m.display_name}")
except Exception as e:
    print(f"\nAn error occurred while listing models: {e}")
    print("This often indicates an issue with your API Key or network connectivity.")

print("\n--- End of Model List ---")