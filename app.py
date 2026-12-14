from pathlib import Path
import json
import time

from flask import Flask, render_template, request, jsonify, Response
from src.chat_database import *
from src.memory.chat_memory import *
from src.web.response_utils import generate_answer
from src.memory.chat_memory import *
from src.evaluation.automatic_evaluator import run_evaluation
from src.evaluation.calculate_metrics import calculate_metrics
from src.question_type_detection.initialize_detector import question_detector
from src.web.generate_evaluation_answer import generate_evaluation_answer

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = DATA_DIR / "chat_history.db"
DB_VC_DIR = DATA_DIR / "vector_db"
RESULTS_FILE = DATA_DIR / "evaluation" / "evaluation_results.json"
SCORES_FILE = DATA_DIR / "evaluation" / "automatic_scores.json"
REPORT_FILE = DATA_DIR / "evaluation" / "metrics_report.json"

# Initialize chat history database
initialize_database(DB_DIR)

app = Flask(
    __name__,
    template_folder="Front-end/templates",
    static_folder="Front-end/static"
)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json()

        question = data.get("question", "").strip()
        conversation_id = data.get("conversation_id")

        # Validate Question
        if not question:
            return jsonify({"error": "Please enter a question."}), 400
        
        if len(question) > 2000:
            return jsonify({"error": "Question must not exceed 2000 characters."}), 400
        
        # Validate conversation ID
        if conversation_id is None:
            return jsonify({"error": "Conversation ID is required"}), 400
    
        # Save user question
        step_start = time.perf_counter()
        save_message(
            DATABASE_PATH=DB_DIR,
            conversation_id=conversation_id,
            role="user",
            content=question
        )
        print(f"[Time] Save user message in the database : {time.perf_counter()-step_start:.3f}s")

        question_type= question_detector.detect(question)
        # Extract and store student information in chatbot memory
        step_start = time.perf_counter()
        store_messages(
            DATABASE_PATH=DB_DIR,
            conversation_id=conversation_id,
            question_type=question_type
        )
        print(f"[Time] Extract and store student information in chatbot memory : {time.perf_counter()-step_start:.3f}s")

        step_start = time.perf_counter()
        response_stream = generate_answer(
            question=question,
            db_vector_dir=DB_VC_DIR,
            db_chat_dir=DB_DIR,
            conversation_id=conversation_id,
            question_type=question_type
        )
        print(f"[Time] generate answer : {time.perf_counter()-step_start:.3f}s")
        
        return Response(
            response_stream,
            content_type="application/x-ndjson; charset=utf-8"
        )

    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/refresh_answer", methods=["POST"])
def refresh_answer():
    try:
        data = request.get_json(silent=True) or {}
        question = data.get("question", "").strip()
        evaluation_id = data.get("id")

        # Validate Question
        if not question:
            return jsonify({"error": "Please enter a question."}), 400
        
        if len(question) > 2000:
            return jsonify({"error": "Question must not exceed 2000 characters."}), 400

        # Validate Evaluation ID
        try:
            evaluation_id = int(evaluation_id)
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid evaluation ID."}), 400
        
        response_stream = generate_evaluation_answer(
            question=question,
            db_vector_dir=DB_VC_DIR,
            evaluation_id=evaluation_id,
            results_path=RESULTS_FILE
        )
        
        return Response(
            response_stream,
            content_type="application/x-ndjson; charset=utf-8"
        )

    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/conversations", methods=["GET"])
def getConversations():
    try:
        conversations = get_conversations(DB_DIR)

        return jsonify(conversations)
    
    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/addConversation", methods=["POST"])
def addConversation():
    try:
        conversation_id = create_conversation(DB_DIR)

        return jsonify({
            "message": "Conversation was created successfully.",
            "conversation_id": conversation_id
        })
    
    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/deleteConversation", methods=["DELETE"])
def deleteConversation():
    try:
        data = request.get_json()
        conversation_id = data.get("conversation_id")

        if not conversation_id:
            return jsonify({"error": "Conversation ID is required."}), 400

        deleted = delete_conversation(DB_DIR, conversation_id)

        if not deleted:
            return jsonify({"error": "Conversation not found."}), 404

        return jsonify({
            "message": "Conversation was deleted successfully.",
            "conversation_id": conversation_id
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/renameConversation", methods=["PUT"])
def renameConversation():
    try:
        data = request.get_json()

        conversation_id = data.get("conversation_id")
        new_title = data.get("new_title", "").strip()

        if not conversation_id:
            return jsonify({"error": "Conversation ID is required."}), 400

        if not new_title:
            return jsonify({"error": "New title is required."}), 400

        renamed = rename_conversation(DB_DIR, conversation_id, new_title)

        if not renamed:
            return jsonify({"error": "Conversation not found."}), 404

        return jsonify({
            "message": "Conversation renamed successfully.",
            "conversation_id": conversation_id,
            "new_title": new_title
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/conversations/<int:conversation_id>", methods=["GET"])
def load_conversation(conversation_id):
    try:
        conversation = get_conversation(DB_DIR, conversation_id)

        if conversation is None:
            return jsonify({"error": "Conversation not found"}), 404
        
        return jsonify(conversation), 200
    
    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/evaluation")
def evaluation_page():
    with open(RESULTS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    return render_template("evaluation.html", questions=questions)

@app.route("/api/evaluation/run/<int:question_id>", methods=["POST"])
def start_automatic_evaluation(question_id):
    try:
        result = run_evaluation(question_id)

        return jsonify({"success": True, "data": result})

    except Exception as error:
        return jsonify({ "success": False, "error": str(error) }), 500

@app.route("/api/evaluation/metrics", methods=["GET"])
def get_evaluation_metrics():
    try:
        calculate_metrics()

        with open(REPORT_FILE, "r", encoding="utf-8") as file:
            report = json.load(file)

        return jsonify({"success": True,  "data": report})

    except Exception as error:
        return jsonify({"success": False, "error": str(error)}), 500

@app.route("/api/evaluation/results", methods=["GET"])
def get_evaluation_results():
    try:
        if not SCORES_FILE.exists():
            return jsonify({"success": True, "data": []})

        with open(SCORES_FILE, "r", encoding="utf-8") as file:
            results = json.load(file)

        return jsonify({"success": True, "data": results})

    except Exception as error:
        return jsonify({"success": False, "error": str(error)}), 500
    
if __name__ == "__main__":
    app.run(debug=True,use_reloader=False)

