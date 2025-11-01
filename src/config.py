import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:latest")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "5000"))
    
    DIAGNOSIS_PROMPT = """You are an expert medical AI. Analyze the patient and provide detailed assessment.

Patient: {age} year old {gender}
Symptoms: {symptoms}

Provide response in this EXACT format:

POSSIBLE DISEASES:
- Disease 1 with explanation
- Disease 2 with explanation
- Disease 3 with explanation

MEDICAL SUGGESTIONS:
- Suggestion 1
- Suggestion 2
- Suggestion 3

DIET PLAN:
- Food to eat 1
- Food to eat 2
- Food to avoid 1
- Food to avoid 2
- Hydration advice

LIFESTYLE RECOMMENDATIONS:
- Exercise recommendation
- Sleep recommendation
- Stress management

PRECAUTIONS:
- Warning 1
- Warning 2

Remember: Always recommend consulting healthcare professionals."""

    EMERGENCY_KEYWORDS = ["chest pain", "heart attack", "stroke", "difficulty breathing", 
                         "severe bleeding", "unconscious", "seizure", "can't breathe", "suicide"]
    
    EMERGENCY_MESSAGE = """🚨 MEDICAL EMERGENCY DETECTED 🚨

This requires IMMEDIATE medical attention!

CALL EMERGENCY SERVICES NOW:
- US: 911
- India: 102 or 108
- EU: 112
- UK: 999

Go to nearest emergency room immediately!"""
