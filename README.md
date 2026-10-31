# 🔬 DOCTOR TOKEN ($DOCTOR)

> **Decentralized Medical Bio-Mining & Healthcare DeFi Protocol**  
> **Founder & Chief Architect:** Ali Ahmed  
> **Copyright © 2026 Doctor Token. All Rights Reserved.**

---

## 🌟 Overview

**Doctor Token ($DOCTOR)** is a next-generation decentralized healthcare DeFi and bio-mining platform designed to incentivize medical data validation, node security, and algorithmic emission.

Built as a full-stack Python + SQL web application ready for production and GitHub deployment, Doctor Token features client-and-server Proof-of-Work (PoW) SHA-256 bio-mining, bot-resistant cryptographic CAPTCHA security, on-chain protocol address registries, and the exclusive **Violet Protocol** liquidity vault.

---

## 🚀 Key Features

### 1. 🔐 Authentication & Interactive CAPTCHA
- User registration and login protected with dynamic mathematical and cryptographic **CAPTCHA** challenges.
- Password hashing using PBKDF2/SHA-256 through Werkzeug security.
- Automatic creation of unique miner worker IDs (`DOC-RIG-XXXXXX`) and wallet addresses.

### 2. ⚡ Proof-of-Work (PoW) Bio-Mining Engine
- The token begins mining when you input your miner information (Worker ID, Payout Wallet, CPU/GPU Threads).
- Dynamic browser-based SHA-256 hashing loop utilizing the `crypto.subtle` API.
- Live telemetry console displaying real-time hashrate (MH/s), nonce cycles, difficulty checks, and accepted block shares.

### 3. 🎁 Minimum Allocations
- **Minimum Initial Allocation:** Guaranteed grant of **50.00 $DOCTOR** credited immediately when miner info is registered.
- **Minimum Block Reward:** **2.50 $DOCTOR** rewarded for each solved block that matches the difficulty target.
- **Minimum Payout Threshold:** 100.00 $DOCTOR.

### 4. 🔗 Official Verified Protocol Addresses
- **Pranthy Ecosystem Core Node Address:**  
  `0x71C4B82A96f4e1950dE51A4D4C5e2c56a8F128e6`  
  *(Healthcare provider oracle relay and clinical record validation anchor)*
- **Violet Protocol Treasury & Vault Address:**  
  `0x89F12A0b3456C19D40e4fA14917B4533C556D0B7`  
  *(Multi-chain liquidity reserve, staking yield booster, and token vault)*
- **Ali Ahmed Founder & Genesis Reserve:**  
  `0xAliAhmed7779910D0c701A03d3C98aB15a999DOC`

### 5. 💜 The Glowing Violet Button (Post-Login Feature)
- Once authenticated and logged in, an exclusive glowing **Violet Vault Button** appears in the top navigation and dashboard header.
- Clicking the Violet Button launches the **Violet Protocol Terminal**, allowing miners to claim **+250.00 $DOCTOR** bonus reserve allocations and view real-time bridge telemetry.

---

## 🏗 Architecture & Tech Stack

```
doctor-token/
├── app.py                   # Flask backend REST API & server routes
├── database.py              # SQLite database layer, models & transactions
├── schema.sql               # Relational SQL schema (Users, Blocks, Allocations, Addresses)
├── seed_data.py             # Genesis ledger population script
├── requirements.txt         # Python package dependencies
├── .gitignore               # Repository ignore specifications
├── run.bat                  # Windows one-click runner
├── templates/
│   ├── index.html           # Presentation landing page, addresses, simulator & modals
│   └── dashboard.html       # Full miner cockpit, live terminal & Violet controls
├── static/
│   ├── css/
│   │   └── style.css        # Clean developer-grade light theme UI stylesheet
│   ├── js/
│   │   ├── app.js           # Auth handlers, captcha lifecycle, simulator & modals
│   │   └── mining.js        # SHA-256 Web Proof-of-Work bio-miner engine
│   ├── audio/
│   │   └── read.mp5         # Protocol briefing audio track
│   └── favicon.svg          # High-resolution vector brand favicon
├── read.mp5                 # Audio briefing asset
├── favicon.ico              # Standard root favicon
└── doctor-token.html        # Standalone presentation template
```

---

## 💻 Installation & Quick Start

### Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/doctor-token.git
cd doctor-token
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize & Seed Database
```bash
python seed_data.py
```

### 4. Run the Platform
```bash
python app.py
```
Open your browser and navigate to:  
👉 **`http://127.0.0.1:5000`**

On Windows, you can also double-click **`run.bat`**.

---

## 📊 Database Schema (SQL)

- **`users`**: Miner credentials, synthetic wallet address, worker ID, balance, and hashrate.
- **`protocol_addresses`**: Verified on-chain contracts (Pranthy Node, Violet Vault, Ali Ahmed Genesis Reserve).
- **`mining_blocks`**: Height, previous hash, solved hash, nonce, difficulty, reward, and timestamp.
- **`allocations`**: Transparent audit trail of all token grants and block payouts.

---

## 📜 Copyright & Legal

```
Copyright © 2026 Doctor Token. All Rights Reserved.
Founder & Chief Protocol Architect: Ali Ahmed
```
Unauthorized duplication or malicious reverse engineering of Doctor Token proprietary bio-mining protocols is strictly prohibited.

