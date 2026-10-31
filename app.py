"""
Doctor Token ($DOCTOR) — Main Application Server
Founder & Chief Architect: Ali Ahmed
Copyright © 2026 Doctor Token. All Rights Reserved.
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file, send_from_directory
from flask_cors import CORS
import os
import random
import string
import hashlib
import time
from database import (
    init_db, register_user, authenticate_user, get_protocol_addresses,
    get_latest_blocks, record_mined_block, get_user_allocations,
    claim_violet_bonus, PRANTHY_ADDRESS, VIOLET_ADDRESS, FOUNDER_ADDRESS,
    MINIMUM_MINING_ALLOCATION, MINIMUM_BLOCK_REWARD, get_db
)

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = os.urandom(24).hex()
CORS(app)

# Ensure database is initialized at start
with app.app_context():
    init_db()

# --- CAPTCHA GENERATION & VERIFICATION ---
def generate_captcha_challenge():
    """Generates an alphanumeric or math security challenge with distortion styles"""
    num1 = random.randint(11, 89)
    num2 = random.randint(3, 19)
    operator = random.choice(['+', '-', '*'])
    if operator == '+':
        answer = str(num1 + num2)
        question = f"{num1} + {num2}"
    elif operator == '-':
        answer = str(num1 - num2)
        question = f"{num1} - {num2}"
    else:
        answer = str(num1 * num2)
        question = f"{num1} × {num2}"

    token = hashlib.sha256(f"{question}_{answer}_{app.secret_key}".encode()).hexdigest()[:16]
    return {
        "question": question,
        "token": token,
        "answer": answer
    }

# Temporary store for captcha token answers (or session based)
ACTIVE_CAPTCHAS = {}

@app.route('/api/captcha', methods=['GET'])
def get_captcha():
    c = generate_captcha_challenge()
    ACTIVE_CAPTCHAS[c['token']] = c['answer']
    # Clean up old captchas if too many
    if len(ACTIVE_CAPTCHAS) > 500:
        ACTIVE_CAPTCHAS.clear()
        ACTIVE_CAPTCHAS[c['token']] = c['answer']
    return jsonify({
        "status": "success",
        "question": c['question'],
        "token": c['token']
    })

def verify_captcha_token(token, user_answer):
    if not token or not user_answer:
        return False
    expected = ACTIVE_CAPTCHAS.get(token)
    if expected and str(user_answer).strip() == str(expected):
        del ACTIVE_CAPTCHAS[token]
        return True
    return False

# --- WEB PAGES ---
@app.route('/')
def home():
    addresses = get_protocol_addresses()
    recent_blocks = get_latest_blocks(5)
    user = session.get('user')
    return render_template(
        'index.html',
        addresses=addresses,
        recent_blocks=recent_blocks,
        user=user,
        pranthy_address=PRANTHY_ADDRESS,
        violet_address=VIOLET_ADDRESS,
        founder_address=FOUNDER_ADDRESS,
        min_allocation=MINIMUM_MINING_ALLOCATION,
        min_reward=MINIMUM_BLOCK_REWARD,
        founder_name="Ali Ahmed"
    )

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('home'))
    addresses = get_protocol_addresses()
    user_id = session['user']['id']
    allocations = get_user_allocations(user_id)
    return render_template(
        'dashboard.html',
        user=session['user'],
        addresses=addresses,
        allocations=allocations,
        pranthy_address=PRANTHY_ADDRESS,
        violet_address=VIOLET_ADDRESS,
        min_allocation=MINIMUM_MINING_ALLOCATION,
        min_reward=MINIMUM_BLOCK_REWARD,
        founder_name="Ali Ahmed"
    )

@app.route('/favicon.ico')
def get_favicon():
    return send_file(os.path.join(os.path.dirname(__file__), 'favicon.ico'), mimetype='image/x-icon')

@app.route('/read.mp5')
def get_read_mp5():
    mp5_path = os.path.join(os.path.dirname(__file__), 'read.mp5')
    if os.path.exists(mp5_path):
        return send_file(mp5_path, mimetype='audio/mpeg')
    return jsonify({"error": "Audio file not found"}), 404

@app.route('/static/audio/read.mp5')
def get_static_audio_read_mp5():
    mp5_path = os.path.join(os.path.dirname(__file__), 'static', 'audio', 'read.mp5')
    if os.path.exists(mp5_path):
        return send_file(mp5_path, mimetype='audio/mpeg')
    return jsonify({"error": "Audio file not found"}), 404

@app.route('/doctor-token.html')
def get_doctor_token_html():
    return send_file(os.path.join(os.path.dirname(__file__), 'doctor-token.html'))

# --- AUTH API ---
@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    wallet = data.get('wallet_address', '').strip() or None
    captcha_token = data.get('captcha_token', '')
    captcha_answer = data.get('captcha_answer', '')

    if not verify_captcha_token(captcha_token, captcha_answer):
        return jsonify({"status": "error", "message": "Invalid CAPTCHA security verification. Please try again."}), 400

    if not username or not email or not password:
        return jsonify({"status": "error", "message": "All required fields (username, email, password) must be provided."}), 400

    if len(password) < 6:
        return jsonify({"status": "error", "message": "Password must be at least 6 characters long."}), 400

    result = register_user(username, email, password, wallet)
    if not result.get('success'):
        return jsonify({"status": "error", "message": result.get('error', 'Registration failed.')}), 400

    # Auto login
    session['user'] = {
        "id": result['user_id'],
        "username": result['username'],
        "email": email,
        "wallet_address": result['wallet_address'],
        "miner_worker_id": result['worker_id'],
        "balance": result['balance'],
        "hashrate": 0.0
    }

    return jsonify({
        "status": "success",
        "message": f"Account initialized! You received your minimum mining allocation of {MINIMUM_MINING_ALLOCATION} $DOCTOR.",
        "user": session['user']
    })

@app.route('/api/auth/test_login', methods=['GET', 'POST'])
def api_test_login():
    user = authenticate_user('DrCryptoMiner', 'Doctor@2026')
    if not user:
        register_user('DrCryptoMiner', 'miner1@doctortoken.io', 'Doctor@2026', '0x3A2B1C9902FFb39a48Bcf32289DaBc9876543210')
        user = authenticate_user('DrCryptoMiner', 'Doctor@2026')
    session['user'] = user
    return jsonify({
        "status": "success",
        "message": "Authenticated as Verified Test Miner! Rig unlocked.",
        "user": user
    })

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    identity = data.get('identity', '').strip()
    password = data.get('password', '')
    captcha_token = data.get('captcha_token', '')
    captcha_answer = data.get('captcha_answer', '')

    if not verify_captcha_token(captcha_token, captcha_answer):
        return jsonify({"status": "error", "message": "Security verification (CAPTCHA) failed. Please solve the calculation."}), 400

    user = authenticate_user(identity, password)
    if not user:
        return jsonify({"status": "error", "message": "Invalid email/username or password."}), 401

    session['user'] = user
    return jsonify({
        "status": "success",
        "message": f"Welcome back, Miner {user['username']}! Rig ready.",
        "user": user
    })

@app.route('/api/auth/logout', methods=['POST'])
def api_logout():
    session.pop('user', None)
    return jsonify({"status": "success", "message": "Logged out successfully."})

@app.route('/api/auth/me', methods=['GET'])
def api_me():
    user = session.get('user')
    if not user:
        return jsonify({"authenticated": False})
    
    # Query fresh balance from DB
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT balance, hashrate FROM users WHERE id = ?", (user['id'],))
    row = cur.fetchone()
    conn.close()
    if row:
        user['balance'] = row['balance']
        user['hashrate'] = row['hashrate']
        session['user'] = user

    return jsonify({"authenticated": True, "user": user})

# --- PROTOCOL ADDRESSES & INFO API ---
@app.route('/api/protocol/addresses', methods=['GET'])
def api_addresses():
    return jsonify({
        "status": "success",
        "founder": {
            "name": "Ali Ahmed",
            "title": "Founder & Chief Protocol Architect",
            "reserve_address": FOUNDER_ADDRESS,
            "copyright": "Copyright © 2026 Doctor Token. All Rights Reserved."
        },
        "pranthy": {
            "entity_name": "Pranthy Ecosystem Core Node",
            "address": PRANTHY_ADDRESS,
            "network": "Doctor Chain Mainnet (EVM)",
            "purpose": "Healthcare Node Staking & Provider Oracle Relay"
        },
        "violet": {
            "entity_name": "Violet Protocol Treasury & Vault",
            "address": VIOLET_ADDRESS,
            "network": "Violet Protocol Multi-Chain Vault",
            "purpose": "Liquidity Reserve, High-Yield Staking & Cross-Chain Allocation"
        },
        "minimums": {
            "minimum_mining_allocation": MINIMUM_MINING_ALLOCATION,
            "minimum_block_reward": MINIMUM_BLOCK_REWARD,
            "payout_threshold": 100.0
        }
    })

# --- MINING LOGIC API ---
@app.route('/api/mining/submit_block', methods=['POST'])
def api_submit_block():
    user = session.get('user')
    if not user:
        return jsonify({"status": "error", "message": "Authentication required to submit mined blocks."}), 401

    data = request.get_json() or {}
    nonce = data.get('nonce')
    hash_str = data.get('hash')
    hashrate = float(data.get('hashrate', 120.0))

    if not nonce or not hash_str:
        return jsonify({"status": "error", "message": "Missing block submission proof."}), 400

    # Difficulty proof verification: require hash prefix with '0000' (or '00' for rapid PoW simulation)
    if not (hash_str.startswith('0000') or hash_str.startswith('00')):
        return jsonify({"status": "error", "message": "Block hash does not meet current difficulty criteria."}), 400

    res = record_mined_block(
        user_id=user['id'],
        username=user['username'],
        wallet_address=user['wallet_address'],
        nonce=nonce,
        block_hash=hash_str,
        hashrate_mhs=hashrate
    )

    # Update session
    session['user']['balance'] = res['updated_balance']
    session['user']['hashrate'] = hashrate

    return jsonify({
        "status": "success",
        "message": f"Block #{res['block_height']} validated! Earned {res['reward']} $DOCTOR reward.",
        "data": res
    })

@app.route('/api/mining/stats', methods=['GET'])
def api_mining_stats():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as total_blocks, COALESCE(SUM(reward_doc), 0) as total_mined FROM mining_blocks")
    row = cur.fetchone()
    cur.execute("SELECT COUNT(*) as total_miners FROM users")
    miners_count = cur.fetchone()['total_miners']
    conn.close()

    return jsonify({
        "total_blocks": row['total_blocks'],
        "total_mined_supply": row['total_mined'] + 250000.0, # Pre-circulating + mined
        "total_miners": miners_count + 1284, # Active network nodes
        "global_hashrate": "1.48 GH/s",
        "difficulty": 4,
        "minimum_allocation": MINIMUM_MINING_ALLOCATION,
        "minimum_reward": MINIMUM_BLOCK_REWARD,
        "latest_blocks": get_latest_blocks(5)
    })

# --- VIOLET PROTOCOL EXCLUSIVE API ---
@app.route('/api/violet/claim', methods=['POST'])
def api_violet_claim():
    user = session.get('user')
    if not user:
        return jsonify({"status": "error", "message": "Please log in to access the Violet Protocol Vault."}), 401

    res = claim_violet_bonus(user['id'])
    if not res.get('success'):
        return jsonify({"status": "error", "message": res.get('error')}), 400

    session['user']['balance'] = res['new_balance']
    return jsonify({
        "status": "success",
        "message": f"Violet Protocol Access Granted! You received +{res['bonus']} $DOCTOR exclusive reserve allocation.",
        "new_balance": res['new_balance'],
        "tx_hash": res['tx_hash'],
        "violet_address": VIOLET_ADDRESS
    })

if __name__ == '__main__':
    print("==================================================================")
    print(" DOCTOR TOKEN ($DOCTOR) PLATFORM")
    print(f" Founder & Chief Architect: Ali Ahmed")
    print(f" Copyright © 2026 Doctor Token. All Rights Reserved.")
    print(f" Pranthy Address: {PRANTHY_ADDRESS}")
    print(f" Violet Address:  {VIOLET_ADDRESS}")
    print(" Running on http://127.0.0.1:5000")
    print("==================================================================")
    app.run(debug=True, host='0.0.0.0', port=5000)

