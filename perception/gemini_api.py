# perception/gemini_api.py
import google.generativeai as genai
from utils.config import GEMINI_API_KEY
import json

genai.configure(api_key=GEMINI_API_KEY)

# Set up the model
generation_config = {
  "temperature": 0.1,
  "top_p": 1,
  "top_k": 1,
  "max_output_tokens": 2048,
  # --- Tell Gemini to only output JSON ---
  "response_mime_type": "application/json",
}

safety_settings = [
  {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
  {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
  {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
  {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

model = genai.GenerativeModel(model_name="gemini-1.5-flash-latest",
                              generation_config=generation_config,
                              safety_settings=safety_settings)

def gemini_classify_intent(prompt: str):
    """
    Calls the Gemini Flash model to get a JSON classification.
    """
    try:
        prompt_parts = [prompt]
        response = model.generate_content(prompt_parts)
        # The response is already a JSON object because of response_mime_type
        return json.loads(response.text)
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        # Fallback in case of error
        return {"intent": "GENERAL"}