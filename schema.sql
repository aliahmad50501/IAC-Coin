-- ==============================================================================
-- DOCTOR TOKEN (DOCTOR) — SQLITE DATABASE SCHEMA
-- Founder & Chief Architect: Ali Ahmed
-- Copyright © 2026 Doctor Token. All Rights Reserved.
-- ==============================================================================

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    wallet_address TEXT,
    miner_worker_id TEXT UNIQUE,
    balance REAL DEFAULT 50.0, -- Minimum Initial Allocation given upon registration
    hashrate REAL DEFAULT 0.0,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS protocol_addresses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_name TEXT UNIQUE NOT NULL,
    network TEXT NOT NULL,
    contract_address TEXT NOT NULL,
    description TEXT NOT NULL,
    explorer_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS mining_blocks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    block_height INTEGER UNIQUE NOT NULL,
    previous_hash TEXT NOT NULL,
    block_hash TEXT NOT NULL,
    nonce INTEGER NOT NULL,
    difficulty INTEGER DEFAULT 4,
    miner_username TEXT NOT NULL,
    miner_address TEXT NOT NULL,
    reward_doc REAL NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS mining_telemetry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    worker_id TEXT NOT NULL,
    hashrate_mhs REAL NOT NULL,
    total_hashes INTEGER DEFAULT 0,
    shares_accepted INTEGER DEFAULT 0,
    shares_rejected INTEGER DEFAULT 0,
    session_status TEXT DEFAULT 'STOPPED',
    last_ping TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS allocations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    beneficiary_name TEXT NOT NULL,
    allocation_type TEXT NOT NULL, -- e.g., 'GENESIS_MINIMUM', 'VIOLET_VAULT_RESERVE', 'MINING_PAYOUT'
    amount REAL NOT NULL,
    wallet_address TEXT NOT NULL,
    tx_hash TEXT UNIQUE NOT NULL,
    status TEXT DEFAULT 'CONFIRMED',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

