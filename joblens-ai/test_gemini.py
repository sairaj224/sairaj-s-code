import google.generativeai as genai
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: GEMINI_API_KEY not found.")
else:
    genai.configure(api_key=api_key)
    
    models_to_try = [
        'gemini-1.5-flash',
        'gemini-pro',
        'gemini-1.0-pro',
        'models/gemini-1.5-flash',
        'models/gemini-pro'
    ]
    
    for model_name in models_to_try:
        print(f"Testing model: {model_name}")
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content("Hello, are you working?")
            print(f"SUCCESS: {model_name} responded: {response.text}")
            break
        except Exception as e:
            print(f"FAILED: {model_name} Error: {e}")
