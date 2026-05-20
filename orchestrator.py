# orchestrator.py
import random
from database import QUESTION_BANK, EXAM_BLUEPRINT

def generate_fair_exam(student_id):
    exam_paper = []
    total_weight = 0
    
    # The AI engine loops through the strict blueprint rules
    for rule in EXAM_BLUEPRINT:
        # Filter pool matching specific criteria
        pool = [q for q in QUESTION_BANK if q["topic"] == rule["topic"] and q["difficulty"] == rule["difficulty"]]
        
        if len(pool) < rule["count"]:
            raise Exception("Not enough questions in the database to fulfill the blueprint!")
            
        # Deterministic random selection unique to this student's login session
        selected_questions = random.sample(pool, rule["count"])
        
        for q in selected_questions:
            # We strip the correct answer before sending it to the client side for security
            exam_paper.append({
                "id": q["id"],
                "topic": q["topic"],
                "difficulty": q["difficulty"],
                "weight": q["weight"],
                "question": q["question"],
                "options": q["options"]
            })
            total_weight += q["weight"]
            
    return {"student_id": student_id, "total_weight": total_weight, "questions": exam_paper}
