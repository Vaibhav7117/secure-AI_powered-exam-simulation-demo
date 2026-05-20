# app.py
from flask import Flask, jsonify, request, render_template_string
import jwt
import datetime
from orchestrator import generate_fair_exam
from database import QUESTION_BANK

app = Flask(__name__)
app.config['SECRET_KEY'] = 'macos_datacenter_secure_key_999'

# Track active exam parameters, timestamps, and real-time backend violation tallies
ACTIVE_SESSIONS = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Data Center - Live Exam Demo</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; margin: 40px; background-color: #f5f5f7; color: #1d1d1f; }
        .container { max-width: 650px; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); margin-bottom: 20px;}
        .timer-box { font-size: 20px; font-weight: bold; color: #ff3b30; background: #ffebeb; padding: 10px; border-radius: 6px; display: inline-block; margin-bottom: 15px;}
        .security-badge { font-size: 16px; font-weight: bold; color: #ff9500; background: #fff4e5; padding: 8px 12px; border-radius: 6px; float: right; }
        .q-block { margin-bottom: 20px; padding: 15px; background: #fbfbfd; border-radius: 8px; border-left: 4px solid #0071e3; clear: both; }
        button { padding: 10px 20px; background-color: #0071e3; color: white; border: none; border-radius: 6px; font-size: 16px; cursor: pointer; }
        button:disabled { background-color: #aeaeade4; cursor: not-allowed; }
        pre { background: #1d1d1f; color: #f5f5f7; padding: 15px; border-radius: 8px; overflow-x: auto; font-size: 14px;}
    </style>
</head>
<body>
    <div class="container" id="loginView">
        <h2>🔒 Central Data Center Simulation</h2>
        <p>Enter Student ID to fetch a unique, weight-balanced exam session.</p>
        <input type="text" id="studentId" placeholder="e.g., MAC_STUDENT_A" style="padding: 10px; width: 60%; border-radius: 6px; border: 1px solid #d2d2d7;">
        <button onclick="loginAndStart()">Start Exam</button>
    </div>

    <div class="container" id="examView" style="display:none;">
        <div class="security-badge" id="violationDisplay">Violations: 0 / 3</div>
        <h2 id="studentTitle">Exam Session</h2>
        <div class="timer-box" id="timerDisplay">Time Remaining: 30s</div>
        <div id="questionsContainer"></div>
        <button id="submitBtn" onclick="submitExam()">Submit Answers</button>
    </div>

    <div class="container" id="resultView" style="display:none;">
        <h2>📊 Automated Grading Results</h2>
        <pre id="gradingOutput"></pre>
        <button onclick="window.location.reload()">Reset Demo</button>
    </div>

    <script>
        let sessionToken = "";
        let countdownInterval;
        let timeLeft = 30; 
        let examActive = false;

        async function loginAndStart() {
            let id = document.getElementById('studentId').value;
            if(!id) return alert('Enter a Student ID');

            let response = await fetch(`/api/start-exam?student_id=${id}`);
            let data = await response.json();
            
            sessionToken = data.secure_jwt_token;
            let exam = data.payload;
            examActive = true;

            document.getElementById('loginView').style.display = "none";
            document.getElementById('examView').style.display = "block";
            document.getElementById('studentTitle').innerText = `Exam for: ${exam.student_id}`;

            let container = document.getElementById('questionsContainer');
            container.innerHTML = "";
            exam.questions.forEach((q, idx) => {
                let optionsHtml = q.options.map(opt => `
                    <label style="display:block; margin: 5px 0;">
                        <input type="radio" name="q_${q.id}" value="${opt}"> ${opt}
                    </label>
                `).join('');
                
                container.innerHTML += `
                    <div class="q-block">
                        <p><strong>Q${idx+1}. ${q.question}</strong> <span style="color:#86868b">(${q.weight} points)</span></p>
                        ${optionsHtml}
                    </div>
                `;
            });

            countdownInterval = setInterval(() => {
                timeLeft--;
                document.getElementById('timerDisplay').innerText = `Time Remaining: ${timeLeft}s`;
                if(timeLeft <= 0) {
                    clearInterval(countdownInterval);
                    forceTimeout();
                }
            }, 1000);
        }

        // --- Edge-AI Simulated Monitoring Agents ---
        document.addEventListener("visibilitychange", () => {
            if (document.hidden && examActive) {
                triggerSecurityFlag("TAB_SWITCH_DETECTED", "Candidate switched background tabs or minimized the app window.");
            }
        });

        window.addEventListener("blur", () => {
            if (examActive) {
                triggerSecurityFlag("WINDOW_FOCUS_LOST", "Candidate mouse-clicked outside the primary web test frame.");
            }
        });

        async function triggerSecurityFlag(violationType, description) {
            if (!examActive) return;
            console.warn(`⚠️ ALARM TRIGGERED: ${violationType}`);
            
            let response = await fetch('/api/security-log', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer ' + sessionToken
                },
                body: JSON.stringify({ violation: violationType, details: description })
            });

            let statusReport = await response.json();
            
            if (statusReport.status === "HARD_LOCKOUT") {
                executeTerminalLockout(statusReport);
            } else {
                document.getElementById('violationDisplay').innerText = `Violations: ${statusReport.current_violations} / 3`;
                document.getElementById('violationDisplay').style.color = "#ff3b30";
                alert(`⚠️ SECURITY WARNING: ${description}\\nViolations: ${statusReport.current_violations}/3. Reaching more than 3 triggers an immediate failure!`);
            }
        }

        function executeTerminalLockout(failureData) {
            examActive = false;
            clearInterval(countdownInterval);
            document.getElementById('examView').style.display = "none";
            document.getElementById('resultView').style.display = "block";
            document.getElementById('gradingOutput').innerText = JSON.stringify(failureData, null, 2);
            alert("❌ SYSTEM TERMINATED: You committed more than 3 telemetry violations. Your session has been revoked by the data center.");
        }

        function forceTimeout() {
            document.getElementById('timerDisplay').innerText = "❌ SESSION EXPIRED";
            document.getElementById('submitBtn').disabled = true;
            submitExam(true);
        }

        async function submitExam(isForced = false) {
            examActive = false;
            clearInterval(countdownInterval);
            
            let answers = {};
            let inputs = document.querySelectorAll('input[type="radio"]:checked');
            inputs.forEach(input => {
                let qId = input.name.replace('q_', '');
                answers[qId] = input.value;
            });

            let response = await fetch('/api/submit-exam', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer ' + sessionToken
                },
                body: JSON.stringify({ answers: answers, forced: isForced })
            });

            let result = await response.json();
            document.getElementById('examView').style.display = "none";
            document.getElementById('resultView').style.display = "block";
            document.getElementById('gradingOutput').innerText = JSON.stringify(result, null, 2);
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/start-exam', methods=['GET'])
def start_exam():
    student_id = request.args.get('student_id', 'ANONYMOUS_CANDIDATE')
    generated_payload = generate_fair_exam(student_id)
    
    ACTIVE_SESSIONS[student_id] = {
        "allowed_questions": [q["id"] for q in generated_payload["questions"]],
        "violations_count": 0,
        "logs": []
    }
    
    token = jwt.encode({
        'sub': student_id,
        'iat': datetime.datetime.utcnow(),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=5)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({"secure_jwt_token": token, "payload": generated_payload})

# New Real-Time Security Telemetry Logging Endpoint
@app.route('/api/security-log', methods=['POST'])
def log_security_violation():
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return jsonify({"error": "Unauthorized endpoint access attempt"}), 401
    
    token = auth_header.split(' ')[1]
    try:
        decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        student_id = decoded['sub']
    except jwt.PyJWTError:
        return jsonify({"error": "Session token invalid or expired"}), 403

    data = request.get_json() or {}
    session = ACTIVE_SESSIONS.get(student_id)
    
    if not session:
        return jsonify({"error": "Active target session profile not found"}), 400

    # Log and increment violation counters on the safe backend
    session["violations_count"] += 1
    session["logs"].append({
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "type": data.get("violation"),
        "details": data.get("details")
    })

    # Strict Automated Failure Lockout Trigger Condition
    if session["violations_count"] > 3:
        ACTIVE_SESSIONS.pop(student_id, None) # Erase session clearance tokens immediately
        return jsonify({
            "status": "HARD_LOCKOUT",
            "verdict": "FAILED_BY_PROCTOR_INTERVENTION",
            "student_id": student_id,
            "final_score": 0,
            "error_summary": f"Exam forcefully closed. Candidate committed {session['violations_count']} security structural infractions.",
            "incidents_logged": session["logs"]
        }), 403

    return jsonify({
        "status": "PROCEED_WITH_WARNING",
        "current_violations": session["violations_count"],
        "max_allowed": 3
    })

@app.route('/api/submit-exam', methods=['POST'])
def submit_exam():
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return jsonify({"error": "Bad transmission payload key alignment."}), 401
    
    token = auth_header.split(' ') [1]
    try:
        decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        student_id = decoded['sub']
    except jwt.PyJWTError:
        return jsonify({"status": "HARD_LOCKOUT", "score": 0, "error": "Token expired before submission hit data center servers."}), 403

    if student_id not in ACTIVE_SESSIONS:
        return jsonify({"status": "REJECTED", "error": "Session profile cleared or failed out via proctor telemetry limits."}), 403

    data = request.get_json() or {}
    user_answers = data.get('answers', {})
    
    total_score = 0
    max_possible = 0
    breakdown = []
    
    session_info = ACTIVE_SESSIONS.get(student_id)
    
    for q_id in session_info["allowed_questions"]:
        question_node = next((q for q in QUESTION_BANK if q["id"] == int(q_id)), None)
        if question_node:
            weight = question_node["weight"]
            max_possible += weight
            correct_ans = question_node["answer"]
            submitted_ans = user_answers.get(str(q_id), "No Answer")
            
            is_correct = (submitted_ans == correct_ans)
            if is_correct:
                total_score += weight
                
            breakdown.append({
                "question_id": q_id,
                "weight": weight,
                "submitted_answer": submitted_ans,
                "verdict": "CORRECT" if is_correct else "INCORRECT"
            })
            
    ACTIVE_SESSIONS.pop(student_id, None)

    return jsonify({
        "status": "SUCCESSFULLY_GRADED",
        "student_id": student_id,
        "points_earned": total_score,
        "max_possible_points": max_possible,
        "itemized_breakdown": breakdown
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
