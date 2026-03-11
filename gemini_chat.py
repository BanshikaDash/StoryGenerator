import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')

class GeminiChat:
    def __init__(self):
        # Retrieve the API key from an environment variable
        api_key = GOOGLE_API_KEY
        if not api_key:
            raise ValueError("Google API key not found in environment variables.")

        self.client = genai.Client(api_key=api_key)

    def send_message(self, prompt, temperature=0.9, top_p=1.0):
        """
        Send a message to the Gemini model with specified temperature and top probability.
        """
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config={
                    'temperature': temperature,
                    'top_p': top_p
                }
            )
            return response.text.strip()
        except Exception as e:
            print(f"Error in generating response: {e}")
            return None

# Example usage
if __name__ == "__main__":
    gemini_chat = GeminiChat()
    response = gemini_chat.send_message("Hello, Gemini! How are you today?", temperature=0.7, top_p=1.0)
    if response:
        print("Gemini's response:", response)
    else:
        print("Failed to get response from Gemini.")