"""
Doctor Token ($DOCTOR) Database Layer
Founder & Chief Architect: Ali Ahmed
Copyright © 2026 Doctor Token. All Rights Reserved.
"""

import sqlite3
import os
import hashlib
import time
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'doctor_token.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

# Official Protocol Addresses
PRANTHY_ADDRESS = "0x71C4B82A96f4e1950dE51A4D4C5e2c56a8F128e6"
VIOLET_ADDRESS = "0x89F12A0b3456C19D40e4fA14917B4533C556D0B7"
FOUNDER_ADDRESS = "0xAliAhmed7779910D0c701A03d3C98aB15a999DOC"
MINIMUM_MINING_ALLOCATION = 50.0  # Instant initial allocation grant upon miner activation
MINIMUM_BLOCK_REWARD = 2.50      # Minimum allocation per validated block

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    conn.commit()

    # Seed protocol addresses if empty
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM protocol_addresses")
    if cur.fetchone()[0] == 0:
        seed_addresses = [
            (
                "Pranthy Ecosystem Core Node",
                "Doctor Chain Mainnet (EVM)",
                PRANTHY_ADDRESS,
                "Decentralized Oracle & Healthcare Provider Relay Anchor for Doctor Token ecosystem.",
                "https://etherscan.io/address/" + PRANTHY_ADDRESS
            ),
            (
                "Violet Protocol Treasury & Vault",
                "Doctor Chain Mainnet / Violet Bridge",
                VIOLET_ADDRESS,
                "Exclusive Liquidity Reserve, Staking Vault, and Cross-chain Asset Pool for Violet Protocol members.",
                "https://etherscan.io/address/" + VIOLET_ADDRESS
            ),
            (
                "Ali Ahmed Founder & Genesis Reserve",
                "Doctor Chain Genesis",
                FOUNDER_ADDRESS,
                "Master Governance, Protocol Architecture & Development Multi-Sig led by Founder Ali Ahmed.",
                "https://etherscan.io/address/" + FOUNDER_ADDRESS
            )
        ]
        cur.executemany("""
            INSERT INTO protocol_addresses (entity_name, network, contract_address, description, explorer_url)
            VALUES (?, ?, ?, ?, ?)
        """, seed_addresses)
        conn.commit()

    # Genesis block if empty
    cur.execute("SELECT COUNT(*) FROM mining_blocks")
    if cur.fetchone()[0] == 0:
        genesis_prev = "0000000000000000000000000000000000000000000000000000000000000000"
        genesis_payload = "Genesis Block - Doctor Token - Founder Ali Ahmed - 2026"
        genesis_hash = hashlib.sha256(genesis_payload.encode()).hexdigest()
        cur.execute("""
            INSERT INTO mining_blocks (block_height, previous_hash, block_hash, nonce, difficulty, miner_username, miner_address, reward_doc)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (1, genesis_prev, genesis_hash, 133742, 4, "Ali_Ahmed_Founder", FOUNDER_ADDRESS, 1000.0))
        conn.commit()

    conn.close()

def register_user(username, email, password, wallet_address=None):
    conn = get_db()
    cur = conn.cursor()
    password_hash = generate_password_hash(password)
    worker_id = f"DOC-RIG-{hashlib.md5(username.encode()).hexdigest()[:6].upper()}"
    if not wallet_address:
        # Generate deterministic synthetic wallet address for the miner
        wallet_address = "0x" + hashlib.sha256(f"{username}{time.time()}".encode()).hexdigest()[:40]

    try:
        cur.execute("""
            INSERT INTO users (username, email, password_hash, wallet_address, miner_worker_id, balance)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (username, email, password_hash, wallet_address, worker_id, MINIMUM_MINING_ALLOCATION))
        user_id = cur.lastrowid

        # Insert Genesis minimum allocation record
        tx_hash = "0x" + hashlib.sha256(f"alloc-{user_id}-{time.time()}".encode()).hexdigest()
        cur.execute("""
            INSERT INTO allocations (user_id, beneficiary_name, allocation_type, amount, wallet_address, tx_hash)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, username, "GENESIS_MINIMUM_START_GRANT", MINIMUM_MINING_ALLOCATION, wallet_address, tx_hash))

        conn.commit()
        return {"success": True, "user_id": user_id, "username": username, "worker_id": worker_id, "wallet_address": wallet_address, "balance": MINIMUM_MINING_ALLOCATION}
    except sqlite3.IntegrityError as e:
        return {"success": False, "error": "Username or email already exists."}
    finally:
        conn.close()

def authenticate_user(email_or_username, password):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM users WHERE email = ? OR username = ?
    """, (email_or_username, email_or_username))
    user = cur.fetchone()
    conn.close()

    if user and check_password_hash(user['password_hash'], password):
        return {
            "id": user['id'],
            "username": user['username'],
            "email": user['email'],
            "wallet_address": user['wallet_address'],
            "miner_worker_id": user['miner_worker_id'],
            "balance": user['balance'],
            "hashrate": user['hashrate']
        }
    return None

def get_protocol_addresses():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM protocol_addresses ORDER BY id ASC")
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_latest_blocks(limit=10):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM mining_blocks ORDER BY block_height DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def record_mined_block(user_id, username, wallet_address, nonce, block_hash, hashrate_mhs=125.4):
    conn = get_db()
    cur = conn.cursor()

    # Get latest block height and hash
    cur.execute("SELECT block_height, block_hash FROM mining_blocks ORDER BY block_height DESC LIMIT 1")
    latest = cur.fetchone()
    new_height = (latest['block_height'] + 1) if latest else 1
    prev_hash = latest['block_hash'] if latest else "0" * 64

    reward = MINIMUM_BLOCK_REWARD

    cur.execute("""
        INSERT INTO mining_blocks (block_height, previous_hash, block_hash, nonce, difficulty, miner_username, miner_address, reward_doc)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (new_height, prev_hash, block_hash, nonce, 4, username, wallet_address, reward))

    # Update miner balance and hashrate
    cur.execute("""
        UPDATE users 
        SET balance = balance + ?, hashrate = ?
        WHERE id = ?
    """, (reward, hashrate_mhs, user_id))

    # Insert allocation record
    tx_hash = "0x" + hashlib.sha256(f"mine-{new_height}-{block_hash}".encode()).hexdigest()
    cur.execute("""
        INSERT INTO allocations (user_id, beneficiary_name, allocation_type, amount, wallet_address, tx_hash)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, username, "MINING_BLOCK_REWARD", reward, wallet_address, tx_hash))

    conn.commit()

    # Get updated user info
    cur.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
    updated_balance = cur.fetchone()['balance']
    conn.close()

    return {
        "block_height": new_height,
        "block_hash": block_hash,
        "reward": reward,
        "updated_balance": updated_balance,
        "tx_hash": tx_hash
    }

def get_user_allocations(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM allocations WHERE user_id = ? ORDER BY id DESC LIMIT 20", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def claim_violet_bonus(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()
    if not user:
        conn.close()
        return {"success": False, "error": "User not found"}

    # Check if user already claimed Violet special allocation
    cur.execute("SELECT id FROM allocations WHERE user_id = ? AND allocation_type = 'VIOLET_VAULT_BONUS'", (user_id,))
    existing = cur.fetchone()
    if existing:
        conn.close()
        return {"success": False, "error": "Violet Protocol bonus allocation already claimed for this account."}

    bonus = 250.0 # Special Violet allocation
    tx_hash = "0x" + hashlib.sha256(f"violet-{user_id}-{time.time()}".encode()).hexdigest()

    cur.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (bonus, user_id))
    cur.execute("""
        INSERT INTO allocations (user_id, beneficiary_name, allocation_type, amount, wallet_address, tx_hash)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, user['username'], "VIOLET_VAULT_BONUS", bonus, user['wallet_address'], tx_hash))
    conn.commit()

    cur.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
    new_bal = cur.fetchone()['balance']
    conn.close()

    return {"success": True, "bonus": bonus, "new_balance": new_bal, "tx_hash": tx_hash}

