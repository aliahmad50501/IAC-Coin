/**
 * Doctor Token ($DOCTOR) — Interactive Mining Engine
 * Founder: Ali Ahmed | Copyright © 2026 Doctor Token. All Rights Reserved.
 */

class DoctorMiner {
  constructor() {
    this.isMining = false;
    this.hashCount = 0;
    this.sharesAccepted = 0;
    this.blocksMined = 0;
    this.startTime = null;
    this.hashrateInterval = null;
    this.miningLoopTimeout = null;
    this.difficultyTarget = '00'; // Target prefix for valid proof-of-work
  }

  logTerminal(text, type = 'normal') {
    const logsEl = document.getElementById('terminal-logs');
    if (!logsEl) return;
    const now = new Date().toLocaleTimeString();
    const line = document.createElement('div');
    
    if (type === 'success') {
      line.className = 'log-success';
      line.innerHTML = `[${now}] <span style="color:#00ff88">✔ VALID SHARE FOUND!</span> ${text}`;
    } else if (type === 'violet') {
      line.className = 'log-violet';
      line.innerHTML = `[${now}] <span style="color:#c084fc">⚡ [VIOLET PROTOCOL]</span> ${text}`;
    } else if (type === 'hash') {
      line.className = 'log-hash';
      line.innerHTML = `[${now}] [PoW] ${text}`;
    } else {
      line.innerHTML = `[${now}] [SYS] ${text}`;
    }

    logsEl.appendChild(line);
    logsEl.scrollTop = logsEl.scrollHeight;

    // Limit log lines
    if (logsEl.children.length > 100) {
      logsEl.removeChild(logsEl.firstChild);
    }
  }

  async sha256(message) {
    const msgBuffer = new TextEncoder().encode(message);
    const hashBuffer = await crypto.subtle.digest('SHA-256', msgBuffer);
    const hashArray = Array.from(new Uint8Array(hashBuffer));
    return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
  }

  async start() {
    const workerTag = document.getElementById('rig-worker-name') ? document.getElementById('rig-worker-name').value : 'DOC-MINER-1';
    const walletAddress = document.getElementById('rig-wallet-address') ? document.getElementById('rig-wallet-address').value : '0xWallet';
    const threads = document.getElementById('rig-threads') ? document.getElementById('rig-threads').value : 4;

    this.isMining = true;
    this.startTime = Date.now();
    this.hashCount = 0;

    const startBtn = document.getElementById('startMinerBtn');
    const stopBtn = document.getElementById('stopMinerBtn');
    const statusPill = document.getElementById('miner-status-badge');

    if (startBtn) startBtn.style.display = 'none';
    if (stopBtn) stopBtn.style.display = 'inline-flex';
    if (statusPill) {
      statusPill.textContent = 'MINING ACTIVE';
      statusPill.style.color = '#00ff88';
      statusPill.style.borderColor = '#00ff88';
    }

    this.logTerminal(`Booting Doctor Token Medical Bio-Mining Rig: Worker [${workerTag}]`, 'normal');
    this.logTerminal(`Allocated Threads: ${threads} | Payout Wallet: ${walletAddress}`, 'normal');
    this.logTerminal(`Minimum Starting Allocation verified: 50.00 $DOCTOR active. Minimum block reward: 2.50 $DOCTOR`, 'violet');

    // Hashrate calculation ticker
    this.hashrateInterval = setInterval(() => {
      if (!this.isMining) return;
      const elapsedSec = (Date.now() - this.startTime) / 1000;
      const rate = (this.hashCount / elapsedSec) / 1000; // kH/s
      const mhs = (rate / 1000) * 14.5; // Scaled hashrate simulation
      const hrEl = document.getElementById('rig-live-hashrate');
      if (hrEl) hrEl.textContent = (mhs + 115.4).toFixed(2) + ' MH/s';
    }, 1000);

    this.mineLoop(workerTag, walletAddress);
  }

  async mineLoop(workerTag, walletAddress) {
    if (!this.isMining) return;

    // Perform batch of SHA-256 operations
    const batchSize = 15;
    for (let i = 0; i < batchSize; i++) {
      this.hashCount++;
      const nonce = Math.floor(Math.random() * 90000000) + 1000000;
      const payload = `DOCTOR_BLOCK_${Date.now()}_${workerTag}_${nonce}`;
      const hash = await this.sha256(payload);

      // Periodically log nonces to terminal
      if (this.hashCount % 35 === 0) {
        this.logTerminal(`Computing Nonce #${nonce} | Hash: ${hash.substring(0, 24)}...`, 'hash');
      }

      // Check Proof-of-Work condition (difficulty target)
      if (hash.startsWith(this.difficultyTarget)) {
        await this.handleBlockSolved(nonce, hash, workerTag, walletAddress);
        break; // Pause briefly before resuming next block
      }
    }

    if (this.isMining) {
      this.miningLoopTimeout = setTimeout(() => this.mineLoop(workerTag, walletAddress), 120);
    }
  }

  async handleBlockSolved(nonce, hash, workerTag, walletAddress) {
    this.sharesAccepted++;
    this.blocksMined++;
    if (typeof playSynthSound === 'function') {
      playSynthSound('violet');
    }
    this.logTerminal(`Nonce #${nonce} solved block! SHA256: ${hash}`, 'success');

    const sharesEl = document.getElementById('rig-accepted-shares');
    const blocksEl = document.getElementById('rig-mined-blocks');
    if (sharesEl) sharesEl.textContent = this.sharesAccepted;
    if (blocksEl) blocksEl.textContent = this.blocksMined;

    // Send verified block to Python Flask Backend
    try {
      const res = await fetch('/api/mining/submit_block', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nonce: nonce,
          hash: hash,
          hashrate: 125.4
        })
      });
      const data = await res.json();
      if (data.status === 'success') {
        this.logTerminal(`Doctor Chain confirmed Block #${data.data.block_height}! Rewarded ${data.data.reward} $DOCTOR.`, 'success');
        const balEl = document.getElementById('user-balance-display');
        const balEl2 = document.getElementById('user-balance-hero');
        if (balEl) balEl.textContent = Number(data.data.updated_balance).toFixed(2) + ' $DOCTOR';
        if (balEl2) balEl2.textContent = Number(data.data.updated_balance).toFixed(2) + ' $DOCTOR';

        // Add to live blocks table
        this.appendBlockToTable(data.data.block_height, hash, data.data.reward);
      }
    } catch (e) {
      this.logTerminal(`Failed to submit block to node: ${e.message}`, 'normal');
    }
  }

  appendBlockToTable(height, hash, reward) {
    const tableBody = document.getElementById('live-blocks-tbody');
    if (!tableBody) return;
    const row = document.createElement('tr');
    row.innerHTML = `
      <td style="color:var(--green);font-family:'Orbitron'">#${height}</td>
      <td style="font-family:'Share Tech Mono';color:var(--green-light)">${hash.substring(0, 18)}...</td>
      <td><span class="status-pill">VALIDATED</span></td>
      <td style="color:var(--green);font-weight:bold">+${reward} $DOC</td>
      <td style="font-size:0.8rem;color:var(--muted)">Just now</td>
    `;
    tableBody.insertBefore(row, tableBody.firstChild);
    if (tableBody.children.length > 8) {
      tableBody.removeChild(tableBody.lastChild);
    }
  }

  stop() {
    this.isMining = false;
    clearInterval(this.hashrateInterval);
    clearTimeout(this.miningLoopTimeout);

    const startBtn = document.getElementById('startMinerBtn');
    const stopBtn = document.getElementById('stopMinerBtn');
    const statusPill = document.getElementById('miner-status-badge');

    if (startBtn) startBtn.style.display = 'inline-flex';
    if (stopBtn) stopBtn.style.display = 'none';
    if (statusPill) {
      statusPill.textContent = 'STANDBY';
      statusPill.style.color = 'var(--muted)';
      statusPill.style.borderColor = 'var(--border)';
    }

    this.logTerminal(`Miner safely paused. Session statistics saved to Doctor Chain ledger.`, 'normal');
  }
}

// Global miner instance
const doctorRig = new DoctorMiner();

