import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv('GOOGLE_API_KEY')

print(f"API Key found: {api_key[:10]}..." if api_key else "No API key found!")

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    response = model.generate_content("Say hello")
    print(f"Response: {response.text}")
else:
    print("ERROR: API key not loaded from .env file")