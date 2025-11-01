from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from loguru import logger
import sys
from src.config import Config
from src.diagnosis_engine import DiagnosisEngine

logger.remove()
logger.add(sys.stdout, level="INFO")

app = Flask(__name__)
app.config["SECRET_KEY"] = Config.SECRET_KEY
CORS(app)

engine = DiagnosisEngine()

logger.info("Medical Diagnosis Chatbot Started")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/diagnose", methods=["POST"])
def diagnose():
    try:
        data = request.get_json()
        
        symptoms = data.get("symptoms", "").strip()
        age = data.get("age")
        gender = data.get("gender", "").strip()
        
        if not symptoms:
            return jsonify({"error": "Symptoms required"}), 400
        
        if not age or age < 1 or age > 120:
            return jsonify({"error": "Valid age (1-120) required"}), 400
        
        if gender not in ["Male", "Female", "Other"]:
            return jsonify({"error": "Valid gender required"}), 400
        
        logger.info(f"Request: Age={age}, Gender={gender}, Symptoms={symptoms[:50]}")
        
        diagnosis = engine.diagnose(symptoms, age, gender)
        report = engine.generate_report(diagnosis, symptoms, age, gender)
        diagnosis['report'] = report
        
        return jsonify(diagnosis)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/health", methods=["GET"])
def health():
    try:
        engine.client.list()
        return jsonify({
            "status": "healthy",
            "model": Config.OLLAMA_MODEL
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500

if __name__ == "__main__":
    logger.info(f"Starting on {Config.HOST}:{Config.PORT}")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
