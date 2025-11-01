import ollama
from typing import Dict
from loguru import logger
from src.config import Config

class DiagnosisEngine:
    def __init__(self):
        self.client = ollama.Client(host=Config.OLLAMA_BASE_URL)
        self.model = Config.OLLAMA_MODEL
        logger.info(f"Engine initialized with {self.model}")
    
    def check_emergency(self, symptoms: str) -> bool:
        symptoms_lower = symptoms.lower()
        for keyword in Config.EMERGENCY_KEYWORDS:
            if keyword in symptoms_lower:
                logger.warning(f"Emergency: {keyword}")
                return True
        return False
    
    def diagnose(self, symptoms: str, age: int, gender: str) -> Dict:
        try:
            if self.check_emergency(symptoms):
                return {
                    "emergency": True,
                    "message": Config.EMERGENCY_MESSAGE,
                    "diseases": ["EMERGENCY - Seek immediate help"],
                    "suggestions": ["CALL EMERGENCY SERVICES NOW"],
                    "diet_plan": ["Not applicable - Emergency"],
                    "lifestyle": ["Get emergency care immediately"],
                    "precautions": ["Call 911 or local emergency number"]
                }
            
            prompt = Config.DIAGNOSIS_PROMPT.format(
                age=age, gender=gender, symptoms=symptoms
            )
            
            logger.info("Generating diagnosis...")
            
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                options={
                    "temperature": Config.LLM_TEMPERATURE,
                    "num_predict": Config.LLM_MAX_TOKENS
                }
            )
            
            text = response['message']['content']
            parsed = self._parse(text)
            parsed['emergency'] = False
            parsed['raw'] = text
            
            return parsed
            
        except Exception as e:
            logger.error(f"Error: {e}")
            return {
                "emergency": False,
                "error": str(e),
                "diseases": ["Error occurred"],
                "suggestions": ["Please try again or consult doctor"],
                "diet_plan": [],
                "lifestyle": [],
                "precautions": []
            }
    
    def _parse(self, text: str) -> Dict:
        result = {
            "diseases": [],
            "suggestions": [],
            "diet_plan": [],
            "lifestyle": [],
            "precautions": []
        }
        
        sections = {
            "POSSIBLE DISEASES": "diseases",
            "MEDICAL SUGGESTIONS": "suggestions",
            "DIET PLAN": "diet_plan",
            "LIFESTYLE": "lifestyle",
            "PRECAUTIONS": "precautions"
        }
        
        current = None
        
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            for key, val in sections.items():
                if key in line.upper():
                    current = val
                    break
            
            if current and line and not any(s in line.upper() for s in sections):
                clean = line.lstrip('-•*0123456789. ').strip()
                if clean and len(clean) > 3:
                    result[current].append(clean)
        
        return result
    
    def generate_report(self, diagnosis: Dict, symptoms: str, age: int, gender: str) -> str:
        report = f"""
╔══════════════════════════════════════════════════╗
║         MEDICAL DIAGNOSIS REPORT                 ║
╚══════════════════════════════════════════════════╝

PATIENT INFO:
  Age:      {age} years
  Gender:   {gender}
  Symptoms: {symptoms}

"""
        
        if diagnosis.get('emergency'):
            report += diagnosis['message']
            return report
        
        if diagnosis.get('diseases'):
            report += "POSSIBLE DISEASES:\n" + "─" * 50 + "\n"
            for i, d in enumerate(diagnosis['diseases'][:5], 1):
                report += f"  {i}. {d}\n"
            report += "\n"
        
        if diagnosis.get('suggestions'):
            report += "MEDICAL SUGGESTIONS:\n" + "─" * 50 + "\n"
            for s in diagnosis['suggestions'][:5]:
                report += f"  • {s}\n"
            report += "\n"
        
        if diagnosis.get('diet_plan'):
            report += "DIET PLAN:\n" + "─" * 50 + "\n"
            for d in diagnosis['diet_plan'][:8]:
                report += f"  • {d}\n"
            report += "\n"
        
        if diagnosis.get('lifestyle'):
            report += "LIFESTYLE:\n" + "─" * 50 + "\n"
            for l in diagnosis['lifestyle'][:5]:
                report += f"  • {l}\n"
            report += "\n"
        
        if diagnosis.get('precautions'):
            report += "PRECAUTIONS:\n" + "─" * 50 + "\n"
            for p in diagnosis['precautions'][:5]:
                report += f"  ⚠ {p}\n"
            report += "\n"
        
        report += "─" * 50 + "\n"
        report += "⚠️ DISCLAIMER: AI-generated for educational purposes.\n"
        report += "   Always consult healthcare professionals.\n"
        report += "─" * 50
        
        return report
