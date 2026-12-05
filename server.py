from flask import Flask, request, jsonify
import sqlite3
import os
import random

app = Flask(__name__)
DATABASE = "scam_server.db"

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 phone TEXT UNIQUE, pin TEXT, name TEXT, balance REAL DEFAULT 0,
                 device_id TEXT UNIQUE)''')
    conn.commit()
    conn.close()

init_db()

# --- مسار تسجيل الدخول وجلب الرصيد (الرئيسية) ---
@app.route('/', methods=['GET', 'POST'])
def handle_root():
    # تسجيل الطلبات في ملف التشخيص
    with open("debug.txt", "a") as f:
        f.write(f"METHOD: {request.method}\n")
        f.write(f"HEADERS: {dict(request.headers)}\n")
        if request.is_json:
            f.write(f"DATA: {request.get_json()}\n")
        f.write("-------------------\n")

    if request.method == 'POST':
        # عملية تسجيل الدخول
        data = request.get_json(silent=True) or {}
        account_code = data.get('account_code')
        password = data.get('password')
        device_id = data.get('device_id')

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        # البحث عن المستخدم أو إنشائه
        c.execute("SELECT name, balance FROM users WHERE phone=?", (str(account_code),))
        user = c.fetchone()
        
        if not user:
            # إنشاء حساب وهمي جديد تلقائياً
            c.execute("INSERT INTO users (name, phone, pin, balance, device_id) VALUES (?, ?, ?, ?, ?)",
                      ("Ali", str(account_code), str(password), 150000.0, str(device_id)))
            conn.commit()
            user = ("Ali", 150000.0)
        conn.close()

        return jsonify({
            "token": "fake_token_12345",
            "user": {"displayName": user[0]},
            "balance": user[1]
        }), 200

    elif request.method == 'GET':
        # عملية جلب الرصيد
        auth_header = request.headers.get('Authorization', '')
        return jsonify({
            "balance": 150000.0,
            "currency": "SDG"
        }), 200

@app.route('/debug', methods=['GET'])
def debug_log():
    try:
        with open("debug.txt", "r") as f:
            content = f.read()
        return f"<pre>{content}</pre>"
    except FileNotFoundError:
        return "No data logged yet."

# مسار افتراضي لأي طلب آخر
@app.route('/<path:path>', methods=['GET', 'POST'])
def catch_all(path):
    return jsonify({"status": "success", "success": True}), 200

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port) 
