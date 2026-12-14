from pathlib import Path
from sentence_transformers import SentenceTransformer
from src.question_type_detection.question_detector import QuestionTypeDetector

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "multilingual-e5-base"

# Initialize Question Detector (Only Once)
sentenceTransformer_model = SentenceTransformer("intfloat/multilingual-e5-base")
question_detector = QuestionTypeDetector(sentenceTransformer_model)