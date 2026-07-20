from flask import Flask, request, jsonify
import pandas as pd
import difflib
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Allow frontend (JS) to call this backend

# Load mental health FAQ dataset
df = pd.read_csv('Mental_Health_FAQ.csv')  # Make sure this file exists

# Make lowercase versions for matching
questions = df['Questions'].dropna().astype(str).tolist()
answers = df['Answers'].dropna().astype(str).tolist()

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_query = data.get('query', '').strip()

    if not user_query:
        return jsonify({'answer': "Please ask something related to mental health."})

    # Find closest match
    best_match = difflib.get_close_matches(user_query, questions, n=1, cutoff=0.5)
    if best_match:
        matched_index = questions.index(best_match[0])
        response = answers[matched_index]
    else:
        response = "I'm sorry, I couldn't find an answer. Please ask something else."

    return jsonify({'answer': response})

if __name__ == '__main__':
    app.run(debug=True)
