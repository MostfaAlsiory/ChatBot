import logging
import os
import requests
import json
from models import TrainingData

logger = logging.getLogger(__name__)

# Gemini API configuration with the provided key
GEMINI_API_KEY = "AIzaSyAAtQ09n5DxUotf9jT0I5Ty76ae69vJtXg"
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

def generate_ai_response(user_message):
    """
    Generate a real AI response using Gemini 2.5 Flash with context from trained data.
    """
    logger.debug(f"Generating real AI response for: {user_message}")
    
    # 1. Retrieve relevant context from our "trained" database
    try:
        context_data = TrainingData.query.all()
        context_text = "Information about Al-Amal Microfinance Bank (بنك الأمل للتمويل الأصغر):\n"
        for item in context_data:
            context_text += f"Question: {item.question}\nAnswer: {item.answer}\n\n"
    except Exception as e:
        logger.error(f"Error retrieving context: {str(e)}")
        context_text = "Information about Al-Amal Microfinance Bank (بنك الأمل للتمويل الأصغر)."

    # 2. Construct the prompt for Gemini
    system_prompt = f"""
    You are a smart AI assistant for Al-Amal Microfinance Bank in Yemen. 
    Your goal is to answer user questions accurately and professionally using the provided context.
    
    Context Information:
    {context_text}
    
    Instructions:
    - Use the provided context to answer questions about the bank.
    - If the answer isn't in the context, use your general knowledge but stay professional and mention you are the bank's assistant.
    - Always respond in the language the user uses (Arabic or English).
    - Be helpful, polite, and encourage the user to use the bank's services like 'PYes' or visit branches if needed.
    """
    
    # Combine system prompt and user message for Gemini
    full_prompt = f"{system_prompt}\n\nUser Question: {user_message}"
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": full_prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 800,
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }

    try:
        # 3. Call Gemini API
        response = requests.post(GEMINI_API_URL, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        
        response_data = response.json()
        
        # Extract text from Gemini response structure
        if "candidates" in response_data and len(response_data["candidates"]) > 0:
            candidate = response_data["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"] and len(candidate["content"]["parts"]) > 0:
                ai_answer = candidate["content"]["parts"][0]["text"].strip()
                logger.info("Successfully generated AI response from Gemini.")
                return ai_answer
        
        logger.error(f"Unexpected Gemini response structure: {response_data}")
        return "عذراً، واجهت مشكلة في معالجة طلبك حالياً. يرجى المحاولة مرة أخرى لاحقاً."
        
    except Exception as e:
        logger.error(f"Error calling Gemini API: {str(e)}")
        return "عذراً، واجهت مشكلة في معالجة طلبك حالياً. يرجى المحاولة مرة أخرى لاحقاً."
