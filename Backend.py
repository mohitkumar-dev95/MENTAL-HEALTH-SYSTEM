from flask import Flask, request, jsonify
from flask_cors import CORS

import pandas as pd
import re
import string
import numpy as np

import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

from sentence_transformers import SentenceTransformer
import faiss

# --------------------------------------------------
# INITIAL SETUP
# --------------------------------------------------

app = Flask(__name__)
CORS(app)

# Download NLTK resources (safe even if already downloaded)
nltk.download('punkt')
nltk.download('stopwords')

stop_words = set(stopwords.words('english'))

# --------------------------------------------------
# LOAD DATASET (USE RELATIVE PATH)
# --------------------------------------------------

FAQ_PATH = "Mental_Health_FAQ.csv"

faq_df = pd.read_csv(FAQ_PATH)

questions = faq_df["Questions"].astype(str).tolist()
answers = faq_df["Answers"].astype(str).tolist()

# --------------------------------------------------
# LOAD MODEL
# --------------------------------------------------

model = SentenceTransformer("bert-base-nli-mean-tokens")
question_embeddings = model.encode(questions, convert_to_numpy=True)

# --------------------------------------------------
# FAISS VECTOR DB
# --------------------------------------------------

dimension = question_embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(question_embeddings)

# --------------------------------------------------
# CRISIS KEYWORDS
# --------------------------------------------------

crisis_keywords = [
    "kill myself", "suicidal", "end my life", "dont want to live",
    "hurt myself", "want to die", "suicide", "cut myself",
    "hang myself", "jump off", "overdose", "self harm",
    "slit my wrist", "i feel empty", "i hate myself",
    "i am worthless", "no hope", "i want to kill myself"
]

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def clean_text(text):
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    return text.strip()

def detect_crisis(text):
    for phrase in crisis_keywords:
        if phrase in text:
            return True
    return False

# --------------------------------------------------
# ROUTES
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():
    return "Flask backend is running!"

@app.route("/chat", methods=["POST"])
def chat():
    try:
        user_input = request.json.get("query", "")
        user_input = clean_text(user_input)

        if not user_input:
            return jsonify({
                "answer": "Please tell me what's on your mind."
            })

        # --------------------------------------------------
        # 1️⃣ CRISIS CHECK (HIGHEST PRIORITY)
        # --------------------------------------------------
        if detect_crisis(user_input):
            return jsonify({
                "answer": (
                    "I'm really sorry that you're feeling this way. "
                    "You are not alone, and your life matters.\n\n"
                    "If you're in immediate danger, please contact emergency services.\n\n"
                    "📞 mohit (India): +91-9999999999\n"
                    "🌐 Befrienders Worldwide: https://www.looking.org\n\n"
                    "If you want, you can talk to me about what you're feeling right now."
                )
            })

        # --------------------------------------------------
        # 2️⃣ GREETING HANDLING
        # --------------------------------------------------
        if any(greet in user_input for greet in ["hello", "hi", "hey"]):
            return jsonify({
                "answer": "Hello. I'm here to support you. How are you feeling today?"
            })

        # --------------------------------------------------
        # 3️⃣ SEMANTIC SEARCH (FAQ)
        # --------------------------------------------------
        user_embedding = model.encode([user_input], convert_to_numpy=True)
        distances, indices = index.search(user_embedding, k=1)

        top_distance = float(distances[0][0])
        best_match_index = int(indices[0][0])

        # NOTE: lower distance = better match
        SIMILARITY_THRESHOLD = 130

        if top_distance > SIMILARITY_THRESHOLD:
            return jsonify({
                "answer": (
                    "I may not have a specific answer, but I'm here to listen. "
                    "Can you tell me more about what you're experiencing?"
                )
            })

        return jsonify({
            "answer": answers[best_match_index]
        })

    except Exception as e:
        return jsonify({
            "answer": "Something went wrong on the server. Please try again."
        }), 500

# --------------------------------------------------
# RUN SERVER
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
