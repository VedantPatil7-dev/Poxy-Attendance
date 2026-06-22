from flask import Flask, render_template_string, request, jsonify, session, redirect
import textwrap
import random
import time

app = Flask(__name__)
app.secret_key = "dyp_secret_key_for_session_management"

# 1. DATABASE LAYER (In-Memory Structures)
STUDENT_DB = {
    "FYCS101": {
        "name": "Vedant Patil",
        "class_stream": "FY B.Sc. CS",
        "email": "vedant@dypvp.edu.in",
        "password": "password123",
        "present_count": 35,
        "absent_count": 6
    }
}

TEACHER_DB = {
    "T101": {
        "name": "Prof. K. Sharma",
        "email": "sharma.k@dypvp.edu.in",
        "password": "teacher123",
        "subjects": ["Advanced C Programming", "Graph Theory"]
    }
}

ACTIVE_LECTURES = {}

# 2. AUTHENTICATION LANDING PAGE TEMPLATE
AUTH_HTML = textwrap.dedent('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DYP ACS - Portal</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
        body { font-family: 'Plus Jakarta Sans', sans-serif; }
    </style>
</head>
<body class="bg-slate-50 min-h-screen flex flex-col justify-center items-center p-4">

    <div class="text-center mb-6">
        <h1 class="text-2xl font-bold text-slate-900 tracking-tight">DR. D.Y. PATIL ACS COLLEGE</h1>
        <p class="text-sm font-medium text-slate-500">Smart Attendance Portal</p>
    </div>

    <div class="bg-white p-6 md:p-8 rounded-2xl shadow-xl w-full max-w-md border border-slate-100 animate-fade-in">
        <div class="flex bg-slate-100 p-1 rounded-xl mb-6">
            <button id="studentTab" onclick="switchRole('student')" class="w-1/2 py-2 text-sm font-semibold rounded-lg bg-white text-blue-600 shadow-xs cursor-pointer">Student</button>
            <button id="teacherTab" onclick="switchRole('teacher')" class="w-1/2 py-2 text-sm font-semibold rounded-lg text-slate-600 cursor-pointer">Teacher</button>
        </div>

        <div id="msgBox" class="hidden p-4 mb-4 text-sm rounded-xl border"></div>

        <form id="loginForm" class="space-y-4">
            <input type="hidden" id="authRole" value="student">
            <div>
                <label id="idLabel" class="block text-xs font-semibold text-slate-600 uppercase mb-1">Roll Number</label>
                <input type="text" id="loginId" placeholder="e.g., FYCS101" class="w-full px-4 py-3 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500 transition-all" required>
            </div>
            <div>
                <label class="block text-xs font-semibold text-slate-600 uppercase mb-1">Password</label>
                <input type="password" id="loginPassword" placeholder="••••••••" class="w-full px-4 py-3 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500 transition-all" required>
            </div>
            <button type="submit" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-3 rounded-xl text-sm transition-all shadow-md shadow-blue-100 cursor-pointer">Sign In</button>
            <div id="regPrompt" class="text-center mt-4">
                <button type="button" onclick="showRegisterView()" class="text-xs text-blue-600 hover:underline font-medium cursor-pointer">New Student? Create an account</button>
            </div>
        </form>

        <form id="registerForm" class="space-y-4 hidden">
            <div>
                <label class="block text-xs font-semibold text-slate-600 uppercase mb-1">Full Name</label>
                <input type="text" id="regName" placeholder="Enter your name" class="w-full px-4 py-3 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500" required>
            </div>
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="block text-xs font-semibold text-slate-600 uppercase mb-1">Roll No</label>
                    <input type="text" id="regRoll" placeholder="FYCS101" class="w-full px-4 py-3 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500" required>
                </div>
                <div>
                    <label class="block text-xs font-semibold text-slate-600 uppercase mb-1">Stream</label>
                    <select id="regClass" class="w-full px-4 py-3 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500">
                        <option>FY B.Sc. CS</option>
                        <option>SY B.Sc. CS</option>
                        <option>TY B.Sc. CS</option>
                    </select>
                </div>
            </div>
            <div>
                <label class="block text-xs font-semibold text-slate-600 uppercase mb-1">College Email</label>
                <input type="email" id="regEmail" placeholder="name@dypvp.edu.in" class="w-full px-4 py-3 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500" required>
            </div>
            <div>
                <label class="block text-xs font-semibold text-slate-600 uppercase mb-1">Password</label>
                <input type="password" id="regPassword" placeholder="••••••••" class="w-full px-4 py-3 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500" required>
            </div>
            <div class="flex gap-2">
                <button type="button" onclick="cancelRegistration()" class="w-1/3 bg-slate-100 text-slate-600 font-medium py-3 rounded-xl text-sm cursor-pointer">Cancel</button>
                <button type="submit" class="w-2/3 bg-blue-600 text-white font-medium py-3 rounded-xl text-sm cursor-pointer">Register Account</button>
            </div>
        </form>
    </div>

    <script>
        function switchRole(role) {
            const studentTab = document.getElementById('studentTab');
            const teacherTab = document.getElementById('teacherTab');
            const idLabel = document.getElementById('idLabel');
            const loginId = document.getElementById('loginId');
            const regPrompt = document.getElementById('regPrompt');
            document.getElementById('authRole').value = role;
            cancelRegistration();

            if (role === 'student') {
                studentTab.className = "w-1/2 py-2 text-sm font-semibold rounded-lg bg-white text-blue-600 shadow-xs cursor-pointer";
                teacherTab.className = "w-1/2 py-2 text-sm font-semibold rounded-lg text-slate-600 cursor-pointer";
                idLabel.textContent = "Roll Number";
                loginId.placeholder = "e.g., FYCS101";
                regPrompt.classList.remove('hidden');
            } else {
                teacherTab.className = "w-1/2 py-2 text-sm font-semibold rounded-lg bg-white text-blue-600 shadow-xs cursor-pointer";
                studentTab.className = "w-1/2 py-2 text-sm font-semibold rounded-lg text-slate-600 cursor-pointer";
                idLabel.textContent = "Teacher ID";
                loginId.placeholder = "e.g., T101";
                regPrompt.classList.add('hidden');
            }
        }

        function showRegisterView() {
            document.getElementById('loginForm').classList.add('hidden');
            document.getElementById('registerForm').classList.remove('hidden');
        }

        function cancelRegistration() {
            document.getElementById('registerForm').classList.add('hidden');
            document.getElementById('loginForm').classList.remove('hidden');
            document.getElementById('msgBox').classList.add('hidden');
        }

        document.getElementById('loginForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const role = document.getElementById('authRole').value;
            const endpoint = role === 'student' ? '/api/login' : '/api/teacher/login';

            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    id_key: document.getElementById('loginId').value,
                    password: document.getElementById('loginPassword').value
                })
            });
            const data = await response.json();
            if(response.ok) { window.location.href = data.redirect; } 
            else { showAlert(data.error, 'error'); }
        });

        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const response = await fetch('/api/register/student', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    name: document.getElementById('regName').value,
                    roll_number: document.getElementById('regRoll').value,
                    class_stream: document.getElementById('regClass').value,
                    email: document.getElementById('regEmail').value,
                    password: document.getElementById('regPassword').value
                })
            });
            const data = await response.json();
            if(response.ok) { showAlert(data.message, 'success'); cancelRegistration(); } 
            else { showAlert(data.error, 'error'); }
        });

        function showAlert(msg, type) {
            const box = document.getElementById('msgBox');
            box.className = `p-4 mb-4 text-sm rounded-xl border \\${type === 'success' ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-rose-50 text-rose-700 border-rose-200'}`;
            box.textContent = msg;
            box.classList.remove('hidden');
        }
    </script>
</body>
</html>
''')

# 3. STUDENT DASHBOARD TEMPLATE (UPDATED WITH 2-MIN VISUAL TIMER UI)
DASHBOARD_HTML = textwrap.dedent('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
        body { font-family: 'Plus Jakarta Sans', sans-serif; }
    </style>
</head>
<body class="bg-slate-50 min-h-screen p-4 md:p-8">
    <div class="max-w-4xl mx-auto space-y-6 animate-fade-in">
        <div class="flex justify-between items-center bg-white p-6 rounded-2xl shadow-xs border border-slate-100">
            <div>
                <h1 class="text-xl font-bold text-slate-800">Welcome, {{ student.name }}</h1>
                <p class="text-xs text-slate-500">{{ student.class_stream }} | Roll No: {{ session.roll_number }}</p>
            </div>
            <a href="/logout" class="text-xs bg-slate-100 text-slate-700 font-semibold px-4 py-2 rounded-xl hover:bg-slate-200 transition-all">Logout</a>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="bg-white p-6 rounded-2xl shadow-xs border border-slate-100 text-center">
                <p class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Attendance Rate</p>
                <p id="attRate" class="text-4xl font-bold text-blue-600 mt-2">
                    {{ ((student.present_count / (student.present_count + student.absent_count)) * 100) | round(1) }}%
                </p>
                <p class="text-xs text-slate-400 mt-1">Excluding Holidays</p>
            </div>
            <div class="bg-white p-6 rounded-2xl shadow-xs border border-slate-100 text-center">
                <p class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Days Present</p>
                <p id="presCount" class="text-4xl font-bold text-emerald-600 mt-2">{{ student.present_count }}</p>
                <p class="text-xs text-slate-400 mt-1">Lectures Logged</p>
            </div>
            <div class="bg-white p-6 rounded-2xl shadow-xs border border-slate-100 text-center">
                <p class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Days Absent</p>
                <p class="text-4xl font-bold text-rose-600 mt-2">{{ student.absent_count }}</p>
                <p class="text-xs text-slate-400 mt-1">Missed Sessions</p>
            </div>
        </div>

        <div class="bg-white p-6 rounded-2xl shadow-xs border border-slate-100">
            <h2 class="text-base font-bold text-slate-800 mb-2">Lecture Attendance Check-in</h2>
            <p class="text-xs text-slate-500 mb-4">Click below to parse the active classroom layout projection link.</p>
            
            <div class="flex flex-col items-center justify-center border-2 border-dashed border-slate-200 rounded-2xl p-8 bg-slate-50 min-h-[250px]">
                <div id="scannerPlaceholder" class="text-center space-y-3">
                    <div class="inline-flex p-4 bg-blue-50 text-blue-600 rounded-full mb-2">
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="w-8 h-8">
                            <path stroke-linecap="round" stroke-linejoin="round" d="M6.827 6.175A2.31 2.31 0 015.186 7.23c-.38.054-.757.112-1.134.175C2.999 7.58 2.25 8.507 2.25 9.574V18a2.25 2.25 0 002.25 2.25h15A2.25 2.25 0 0021.75 18V9.574c0-1.067-.75-1.994-1.802-2.169a47.865 47.865 0 00-1.134-.175 2.31 2.31 0 01-1.64-1.055l-.822-1.316a2.192 2.192 0 00-1.736-1.039 48.774 48.774 0 00-5.232 0 2.192 2.192 0 00-1.736 1.039l-.821 1.316z" />
                        </svg>
                    </div>
                    <div>
                        <button onclick="fetchActiveSession()" class="bg-blue-600 text-white font-semibold px-6 py-3 rounded-xl text-xs shadow-md shadow-blue-100 transition-all hover:bg-blue-700 cursor-pointer">Scan Classroom QR</button>
                    </div>
                </div>
                <div id="scanSimulation" class="hidden text-center space-y-2">
                    <p class="text-xs text-amber-600 font-medium animate-pulse">Syncing session security handshakes...</p>
                </div>
            </div>
        </div>
    </div>

    <div id="otpModal" class="hidden fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
        <div class="bg-white p-6 md:p-8 rounded-3xl shadow-2xl max-w-sm w-full text-center space-y-4 border border-slate-100">
            
            <div class="inline-flex items-center justify-center px-4 py-1.5 bg-rose-50 text-rose-600 font-mono text-sm font-bold rounded-full border border-rose-100 shadow-xs animate-pulse">
                <span id="countdownTimer">02:00</span>
            </div>

            <div>
                <h3 class="text-lg font-bold text-slate-800">Security Gate Challenge</h3>
                <p class="text-xs text-slate-500 mt-1">Input the dynamic code rendering on the room board. Session strictly self-destructs upon clock expiration.</p>
            </div>
            
            <input type="hidden" id="targetSessionId">

            <div class="flex justify-center gap-3 my-2">
                <input type="text" maxlength="1" onkeyup="moveNext(this, 'otp2')" id="otp1" class="w-12 h-12 text-center text-xl font-bold bg-slate-50 border border-slate-200 rounded-xl focus:outline-hidden focus:border-blue-500 focus:bg-white transition-all" />
                <input type="text" maxlength="1" onkeyup="moveNext(this, 'otp3')" id="otp2" class="w-12 h-12 text-center text-xl font-bold bg-slate-50 border border-slate-200 rounded-xl focus:outline-hidden focus:border-blue-500 focus:bg-white transition-all" />
                <input type="text" maxlength="1" onkeyup="moveNext(this, 'otp4')" id="otp3" class="w-12 h-12 text-center text-xl font-bold bg-slate-50 border border-slate-200 rounded-xl focus:outline-hidden focus:border-blue-500 focus:bg-white transition-all" />
                <input type="text" maxlength="1" id="otp4" class="w-12 h-12 text-center text-xl font-bold bg-slate-50 border border-slate-200 rounded-xl focus:outline-hidden focus:border-blue-500 focus:bg-white transition-all" />
            </div>

            <div class="flex gap-3 pt-2">
                <button onclick="closeOtpModal()" class="w-1/3 py-3 bg-slate-100 text-slate-600 font-semibold rounded-xl text-xs hover:bg-slate-200 transition-all cursor-pointer">Cancel</button>
                <button onclick="submitOtpVerification()" class="w-2/3 py-3 bg-blue-600 text-white font-semibold rounded-xl text-xs hover:bg-blue-700 shadow-md shadow-blue-100 transition-all cursor-pointer">Submit Check-in</button>
            </div>
        </div>
    </div>

    <script>
        let timerTracker = null;

        async function fetchActiveSession() {
            document.getElementById('scannerPlaceholder').classList.add('hidden');
            document.getElementById('scanSimulation').classList.remove('hidden');

            const response = await fetch('/api/student/scan-trigger');
            const data = await response.json();

            document.getElementById('scanSimulation').classList.add('hidden');
            document.getElementById('scannerPlaceholder').classList.remove('hidden');

            if(response.ok) {
                document.getElementById('targetSessionId').value = data.session_id;
                document.getElementById('otpModal').classList.remove('hidden');
                document.getElementById('otp1').focus();
                
                // Calculate remaining seconds left based on hard backend timestamp
                startVisualTimer(data.seconds_remaining);
            } else {
                alert(data.error || "No active class lecture found at this time.");
            }
        }

        function startVisualTimer(durationSeconds) {
            if(timerTracker) clearInterval(timerTracker);
            
            let timeLeft = durationSeconds;
            const clockDisplay = document.getElementById('countdownTimer');

            timerTracker = setInterval(() => {
                if(timeLeft <= 0) {
                    clearInterval(timerTracker);
                    alert("Verification Session Expired! You can no longer log presence flags for this room window.");
                    closeOtpModal();
                    return;
                }
                timeLeft--;
                let minutes = Math.floor(timeLeft / 60);
                let seconds = timeLeft % 60;
                clockDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            }, 1000);
        }

        function closeOtpModal() {
            if(timerTracker) clearInterval(timerTracker);
            document.getElementById('otpModal').classList.add('hidden');
            ['otp1', 'otp2', 'otp3', 'otp4'].forEach(id => document.getElementById(id).value = '');
        }

        function moveNext(current, nextFieldId) {
            if (current.value.length >= 1) { document.getElementById(nextFieldId).focus(); }
        }

        async function submitOtpVerification() {
            const pin = document.getElementById('otp1').value + document.getElementById('otp2').value + document.getElementById('otp3').value + document.getElementById('otp4').value;
            const session_id = document.getElementById('targetSessionId').value;

            const response = await fetch('/api/session/verify', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ session_id: session_id, otp: pin })
            });

            const data = await response.json();
            if(response.ok) {
                alert("Attendance logged safely! Dashboard rates recalculated.");
                document.getElementById('presCount').textContent = data.new_present;
                document.getElementById('attRate').textContent = data.new_rate + "%";
                closeOtpModal();
            } else {
                alert(data.error);
            }
        }
    </script>
</body>
</html>
''')

# 4. TEACHER DASHBOARD TEMPLATE (HOOKED FOR REAL-TIME POLLING SIMULATION)
TEACHER_HTML = textwrap.dedent('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Teacher Control Center</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
        body { font-family: 'Plus Jakarta Sans', sans-serif; }
    </style>
</head>
<body class="bg-slate-50 min-h-screen p-4 md:p-8">
    <div class="max-w-5xl mx-auto space-y-6 animate-fade-in">
        <div class="flex justify-between items-center bg-white p-6 rounded-2xl shadow-xs border border-slate-100">
            <div>
                <h1 class="text-xl font-bold text-slate-800">{{ teacher.name }}</h1>
                <p class="text-xs text-slate-500">Instructor Account | Faculty ID: {{ session.teacher_id }}</p>
            </div>
            <a href="/logout" class="text-xs bg-slate-100 text-slate-700 font-semibold px-4 py-2 rounded-xl hover:bg-slate-200">Logout</a>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="bg-white p-6 rounded-2xl border border-slate-100 space-y-4 h-fit shadow-xs">
                <h2 class="text-base font-bold text-slate-800">Launch Attendance QR</h2>
                <div>
                    <label class="block text-xs font-semibold text-slate-500 uppercase mb-1">Select Lecture Course</label>
                    <select id="courseSelect" class="w-full px-3 py-2.5 rounded-xl border border-slate-200 bg-slate-50 text-sm focus:outline-hidden focus:border-blue-500">
                        {% for subject in teacher.subjects %}
                        <option value="{{ subject }}">{{ subject }}</option>
                        {% endfor %}
                    </select>
                </div>
                <button onclick="generateLectureQR()" class="w-full bg-blue-600 text-white font-semibold py-3 rounded-xl text-xs hover:bg-blue-700 shadow-md shadow-blue-100 cursor-pointer transition-all">Generate Lecture QR</button>
            </div>

            <div class="md:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="bg-white p-6 rounded-2xl border border-slate-100 flex flex-col items-center justify-center min-h-[320px] shadow-xs">
                    <div id="qrPlaceholder" class="text-center p-4"><p class="text-xs text-slate-400">No active broadcast session.</p></div>
                    <div id="qrcode" class="p-4 bg-white border border-slate-100 rounded-2xl hidden"></div>
                    <div id="sessionOtpInfo" class="mt-4 text-center hidden">
                        <span class="text-xs font-semibold text-slate-500">Current Validation OTP:</span>
                        <div class="text-2xl font-black text-emerald-600 tracking-widest mt-1" id="liveOtpValue">----</div>
                    </div>
                </div>

                <div class="bg-white p-6 rounded-2xl border border-slate-100 flex flex-col h-[320px] shadow-xs">
                    <h3 class="text-sm font-bold text-slate-800 mb-2 flex items-center gap-2">Live Stream Feed <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span></h3>
                    <div class="flex-1 overflow-y-auto space-y-2 pr-1 text-xs" id="liveLogStream">
                        <div class="text-center text-slate-400 py-12">Waiting for student check-ins...</div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let pollingInterval = null;
        let activeId = "";

        async function generateLectureQR() {
            const response = await fetch('/api/session/create', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ subject: document.getElementById('courseSelect').value })
            });

            if(response.ok) {
                const data = await response.json();
                activeId = data.session_id;
                document.getElementById('qrPlaceholder').classList.add('hidden');
                const qrContainer = document.getElementById('qrcode');
                qrContainer.classList.remove('hidden');
                qrContainer.innerHTML = "";
                
                new QRCode(qrContainer, { text: data.qr_payload, width: 180, height: 180 });
                document.getElementById('sessionOtpInfo').classList.remove('hidden');
                document.getElementById('liveOtpValue').textContent = data.current_otp;

                if(pollingInterval) clearInterval(pollingInterval);
                pollingInterval = setInterval(refreshLiveFeeds, 2000);
            }
        }

        async function refreshLiveFeeds() {
            if(!activeId) return;
            const response = await fetch(`/api/session/logs?session_id=${activeId}`);
            const logs = await response.json();
            const logBox = document.getElementById('liveLogStream');
            
            if(logs.length === 0) {
                logBox.innerHTML = `<div class="text-center text-slate-400 py-12">No check-ins yet for session ${activeId}.</div>`;
                return;
            }
            
            logBox.innerHTML = logs.map(studentName => `
                <div class="p-2.5 bg-emerald-50/70 border border-emerald-100 rounded-xl flex justify-between items-center transition-all">
                    <div><p class="font-bold text-slate-800">${studentName}</p><p class="text-[10px] text-slate-400">Verified On-Screen Entry</p></div>
                    <span class="px-2 py-0.5 bg-emerald-100 text-emerald-700 rounded-md font-semibold text-[10px]">Present</span>
                </div>
            `).join('');
        }
    </script>
</body>
</html>
''')


# --- SERVER BACKEND ROUTING WITH HARD TIMESTAMP LIMIT CHECK ---

@app.route('/')
def home():
    if "roll_number" in session: return redirect('/dashboard')
    if "teacher_id" in session: return redirect('/teacher/dashboard')
    return render_template_string(AUTH_HTML)

@app.route('/api/login', methods=['POST'])
def student_login():
    data = request.get_json() or {}
    roll = data.get('id_key', '').strip().upper()
    if roll in STUDENT_DB and STUDENT_DB[roll]['password'] == data.get('password', ''):
        session['roll_number'] = roll
        return jsonify({"redirect": "/dashboard"}), 200
    return jsonify({"error": "Invalid Student Credentials."}), 401

@app.route('/api/teacher/login', methods=['POST'])
def teacher_login():
    data = request.get_json() or {}
    tid = data.get('id_key', '').strip()
    if tid in TEACHER_DB and TEACHER_DB[tid]['password'] == data.get('password', ''):
        session['teacher_id'] = tid
        return jsonify({"redirect": "/teacher/dashboard"}), 200
    return jsonify({"error": "Invalid Faculty Credentials Key."}), 401

@app.route('/api/session/create', methods=['POST'])
def create_session():
    data = request.get_json() or {}
    generated_otp = str(random.randint(1000, 9999))
    session_id = f"SES-{random.randint(10000, 99999)}"
    
    # Save active creation epoch timestamp to evaluate expiration states later
    ACTIVE_LECTURES[session_id] = {
        "subject": data.get('subject', 'C Programming'),
        "otp": generated_otp,
        "created_at": time.time(), 
        "verified_students": []
    }
    return jsonify({"session_id": session_id, "qr_payload": session_id, "current_otp": generated_otp}), 200

@app.route('/api/student/scan-trigger')
def scan_trigger():
    if not ACTIVE_LECTURES:
        return jsonify({"error": "No active lecture session has been generated by the instructor."}), 404
    
    latest_id = list(ACTIVE_LECTURES.keys())[-1]
    session_data = ACTIVE_LECTURES[latest_id]
    
    # Calculate difference in time
    elapsed = time.time() - session_data['created_at']
    remaining = 120 - elapsed # 120 seconds = 2 Minutes

    if remaining <= 0:
        return jsonify({"error": "This attendance session window has officially expired."}), 410

    return jsonify({"session_id": latest_id, "seconds_remaining": int(remaining)})

@app.route('/api/session/verify', methods=['POST'])
def verify_otp():
    if "roll_number" not in session: return jsonify({"error": "Unauthorized"}), 403
    data = request.get_json() or {}
    sid = data.get('session_id')
    typed_otp = data.get('otp')

    if sid not in ACTIVE_LECTURES:
        return jsonify({"error": "This classroom session has expired or is invalid."}), 400
    
    # CRITICAL BACKEND BOUNDARY WATCH: Check if submission arrived past the 120-second cap
    elapsed = time.time() - ACTIVE_LECTURES[sid]['created_at']
    if elapsed > 120:
        return jsonify({"error": "Security Breach: Entry denied. The 2-minute attendance window has completely elapsed."}), 403

    if ACTIVE_LECTURES[sid]['otp'] != typed_otp:
        return jsonify({"error": "Security Check Failed: Invalid OTP code pin. Try again."}), 400

    roll = session['roll_number']
    student = STUDENT_DB[roll]

    if student['name'] not in ACTIVE_LECTURES[sid]['verified_students']:
        ACTIVE_LECTURES[sid]['verified_students'].append(student['name'])
        student['present_count'] += 1  

    new_rate = round((student['present_count'] / (student['present_count'] + student['absent_count'])) * 100, 1)
    return jsonify({"new_present": student['present_count'], "new_rate": new_rate}), 200

@app.route('/api/session/logs')
def session_logs():
    sid = request.args.get('session_id')
    if sid in ACTIVE_LECTURES:
        return jsonify(ACTIVE_LECTURES[sid]['verified_students'])
    return jsonify([])

@app.route('/dashboard')
def student_dashboard():
    if "roll_number" not in session: return redirect('/')
    return render_template_string(DASHBOARD_HTML, student=STUDENT_DB.get(session['roll_number']))

@app.route('/teacher/dashboard')
def teacher_dashboard():
    if "teacher_id" not in session: return redirect('/')
    return render_template_string(TEACHER_HTML, teacher=TEACHER_DB.get(session['teacher_id']))

@app.route('/api/register/student', methods=['POST'])
def register_student():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    roll_number = data.get('roll_number', '').strip().upper()
    class_stream = data.get('class_stream', '')
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not all([name, roll_number, class_stream, email, password]):
        return jsonify({"error": "All fields are required."}), 400
    if not email.endswith('@dypvp.edu.in'):
        return jsonify({"error": "Must use a valid @dypvp.edu.in email address."}), 400
    if roll_number in STUDENT_DB:
        return jsonify({"error": "Account with this Roll Number already exists."}), 409

    STUDENT_DB[roll_number] = {"name": name, "class_stream": class_stream, "email": email, "password": password, "present_count": 0, "absent_count": 0}
    return jsonify({"message": "Registration complete! You can now log in."}), 201

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True, port=5000)