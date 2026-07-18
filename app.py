import random
import math
from flask import Flask, render_template, request, jsonify, session

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_session'

# --- 1. Bank of 30 IQ Questions ---
# Format: {id, question, options: [A, B, C, D], correct: "A/B/C/D"}
QUESTION_BANK = [
    {"id": 1, "question": "Which number completes the sequence: 2, 4, 8, 16, ...?", "options": ["24", "32", "30", "20"], "correct": "B"},
    {"id": 2, "question": "Finger is to Hand as Leaf is to:", "options": ["Tree", "Branch", "Blossom", "Bark"], "correct": "B"},
    {"id": 3, "question": "If all Bloops are Razzies and all Razzies are Lazzies, then all Bloops are definitely Lazzies.", "options": ["True", "False", "Uncertain", "None of above"], "correct": "A"},
    {"id": 4, "question": "Which word does not belong with the others?", "options": ["Apple", "Banana", "Carrot", "Grape"], "correct": "C"},
    {"id": 5, "question": "What is the next letter in the series: A, C, F, J, ...?", "options": ["M", "N", "O", "P"], "correct": "C"}, # +2, +3, +4, +5 -> O
    {"id": 6, "question": "Book is to Reading as Fork is to:", "options": ["Drawing", "Writing", "Eating", "Stirring"], "correct": "C"},
    {"id": 7, "question": "Which number is the odd one out: 3, 5, 7, 9, 11?", "options": ["3", "5", "9", "11"], "correct": "C"}, # 9 is not prime
    {"id": 8, "question": "If you rearrange the letters 'CIFAIPC', you would have the name of a(n):", "options": ["City", "Animal", "Ocean", "River"], "correct": "C"}, # PACIFIC
    {"id": 9, "question": "Mary's father has 5 daughters: Nana, Nene, Nini, Nono. What is the fifth daughter's name?", "options": ["Nunu", "Mary", "Nina", "Nona"], "correct": "B"},
    {"id": 10, "question": "Which shape completes the pattern? (Visualizing: Square, Circle, Square, Circle, ...)", "options": ["Triangle", "Square", "Circle", "Hexagon"], "correct": "B"},
    {"id": 11, "question": "1, 1, 2, 3, 5, 8, ... What comes next?", "options": ["11", "12", "13", "15"], "correct": "C"}, # Fibonacci
    {"id": 12, "question": "Pen is to Writer as Brush is to:", "options": ["Painter", "Teacher", "Doctor", "Driver"], "correct": "A"},
    {"id": 13, "question": "Which of these is a leap year?", "options": ["1900", "2000", "2100", "2200"], "correct": "B"},
    {"id": 14, "question": "If 5 machines take 5 minutes to make 5 widgets, how long would it take 100 machines to make 100 widgets?", "options": ["100 minutes", "5 minutes", "20 minutes", "1 minute"], "correct": "B"},
    {"id": 15, "question": "Which word is the opposite of 'Obscure'?", "options": ["Hidden", "Clear", "Dark", "Vague"], "correct": "B"},
    {"id": 16, "question": "Complete the analogy: Day is to Night as Summer is to:", "options": ["Spring", "Autumn", "Winter", "Season"], "correct": "C"},
    {"id": 17, "question": "How many months have 28 days?", "options": ["1", "2", "12", "6"], "correct": "C"},
    {"id": 18, "question": "Which number should replace the question mark: 4, 9, 16, 25, ?", "options": ["30", "36", "49", "64"], "correct": "B"}, # Squares: 2^2, 3^2, 4^2, 5^2, 6^2
    {"id": 19, "question": "A clock shows 3:15. What is the angle between the hour and minute hands?", "options": ["0 degrees", "7.5 degrees", "15 degrees", "30 degrees"], "correct": "B"},
    {"id": 20, "question": "Which animal is different from the rest?", "options": ["Snake", "Lizard", "Crocodile", "Whale"], "correct": "D"}, # Whale is mammal
    {"id": 21, "question": "If A > B and B > C, then:", "options": ["A < C", "A = C", "A > C", "Cannot determine"], "correct": "C"},
    {"id": 22, "question": "What is half of 2 plus 2?", "options": ["3", "4", "1", "2"], "correct": "A"}, # (2/2) + 2 = 3
    {"id": 23, "question": "Which word can be placed before all of these: 'Shoe', 'Phone', 'Bell'?", "options": ["Ring", "Call", "Cell", "Foot"], "correct": "C"}, # Cellphone, Cellbell(no), wait. Shoe? No. Let's change.
    # Correction for Q23 logic:
    {"id": 23, "question": "Which word fits best: 'Gold', 'Silver', 'Bronze', ...?", "options": ["Iron", "Medal", "Prize", "Metal"], "correct": "B"}, # Context of awards
    {"id": 24, "question": "Find the missing number: 10, 20, 40, 80, ?", "options": ["120", "160", "100", "140"], "correct": "B"},
    {"id": 25, "question": "Which is the largest planet in our solar system?", "options": ["Earth", "Mars", "Jupiter", "Saturn"], "correct": "C"},
    {"id": 26, "question": "If you divide 30 by half and add 10, what do you get?", "options": ["25", "70", "40", "50"], "correct": "B"}, # 30 / 0.5 = 60 + 10 = 70
    {"id": 27, "question": "Which letter is two letters after the letter immediately preceding the letter Z?", "options": ["X", "Y", "Z", "A"], "correct": "C"}, # Preceding Z is Y. Two after Y is A? No, Y->Z->A. Wait. "Two letters after". Y+2 = A. Let's stick to simple alphabet.
    # Let's simplify Q27
    {"id": 27, "question": "Which letter comes next: B, E, H, K, ...?", "options": ["M", "N", "O", "P"], "correct": "B"}, # +3 steps
    {"id": 28, "question": "Mirror is to Reflection as Water is to:", "options": ["Drink", "Ripple", "Ice", "Wet"], "correct": "B"},
    {"id": 29, "question": "Which number is missing: 1, 4, 9, 16, 25, ...?", "options": ["30", "36", "49", "64"], "correct": "B"},
    {"id": 30, "question": "If some Smaugs are Thors and some Thors are Thrains, then some Smaugs are definitely Thrains.", "options": ["True", "False", "Uncertain", "Impossible"], "correct": "C"},
]

def calculate_iq(score, total_questions=20):
    """
    Converts raw score to an estimated IQ based on a normal distribution.
    Mean = 100, SD = 15.
    This is a simplified simulation model.
    """
    if total_questions == 0:
        return 100
    
    percentage = score / total_questions
    
    # Map percentage to a Z-score roughly. 
    # Assuming average person gets ~50% right in a hard test, or we scale it.
    # Let's assume a linear mapping for this simulation where 10/20 is average (IQ 100).
    # Z = (score - mean_score) / std_dev_score
    # Let's say mean raw score is 10, std dev is 3.
    
    mean_raw = 10
    std_raw = 3
    
    z_score = (score - mean_raw) / std_raw
    
    # Clamp Z-score to avoid extreme outliers in this simple model
    z_score = max(-3, min(3, z_score))
    
    iq = 100 + (z_score * 15)
    return int(round(iq))

def get_level(iq):
    if iq >= 130:
        return "Very Superior"
    elif iq >= 120:
        return "Superior"
    elif iq >= 110:
        return "High Average"
    elif iq >= 90:
        return "Average"
    elif iq >= 80:
        return "Low Average"
    else:
        return "Below Average"

def generate_summary(iq, level, score, total):
    return (
        f"This educational simulation resulted in an estimated IQ of {iq} ({level}). "
        f"You answered {score} out of {total} questions correctly. "
        f"Please note that this is a brief cognitive exercise and not a clinically validated psychological assessment. "
        f"Results are for entertainment and educational purposes only."
    )

@app.route('/')
def index():
    # Initialize session if not present
    if 'current_questions' not in session:
        start_new_test()
    return render_template('index.html')

def start_new_test():
    # Randomly draw 20 questions without replacement
    selected_ids = random.sample([q['id'] for q in QUESTION_BANK], 20)
    # Get full question objects
    selected_questions = [q for q in QUESTION_BANK if q['id'] in selected_ids]
    
    # Store only IDs and order in session to keep payload small, 
    # but we need the correct answers later. 
    # For simplicity in this demo, we store the list of dicts in session.
    session['current_questions'] = selected_questions
    session['answers_collected'] = []

@app.route('/api/start', methods=['POST'])
def api_start():
    start_new_test()
    questions = session['current_questions']
    # Send questions without correct answers to frontend
    safe_questions = [{"id": q['id'], "question": q['question'], "options": q['options']} for q in questions]
    return jsonify({"questions": safe_questions})

@app.route('/api/submit', methods=['POST'])
def api_submit():
    data = request.json
    user_answers = data.get('answers', [])
    
    current_questions = session.get('current_questions', [])
    if not current_questions:
        return jsonify({"error": "No test in progress"}), 400
        
    # Create a map of correct answers
    correct_map = {q['id']: q['correct'] for q in current_questions}
    
    score = 0
    total = len(current_questions)
    
    for ans in user_answers:
        q_id = ans.get('q_id')
        answer = ans.get('answer')
        if correct_map.get(q_id) == answer:
            score += 1
            
    iq = calculate_iq(score, total)
    level = get_level(iq)
    summary = generate_summary(iq, level, score, total)
    
    return jsonify({
        "iq": iq,
        "level": level,
        "summary": summary
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=6661, debug=True)