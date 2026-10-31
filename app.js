/**
 * Doctor Token ($DOCTOR) — Main Application JS
 * Founder: Ali Ahmed | Copyright © 2026 Doctor Token. All Rights Reserved.
 */

let currentCaptchaToken = '';
let sfxEnabled = true;
let isVoiceNarrating = false;

// --- WEB AUDIO SYNTHESIZER ---
const AudioContextClass = window.AudioContext || window.webkitAudioContext;
let appAudioCtx = null;

function initAudioCtx() {
  if (!appAudioCtx && AudioContextClass) {
    appAudioCtx = new AudioContextClass();
  }
}

function playSynthSound(type) {
  if (!sfxEnabled) return;
  try {
    initAudioCtx();
    if (appAudioCtx && appAudioCtx.state === 'suspended') {
      appAudioCtx.resume();
    }
    if (!appAudioCtx) return;
    const osc = appAudioCtx.createOscillator();
    const gain = appAudioCtx.createGain();
    osc.connect(gain);
    gain.connect(appAudioCtx.destination);
    const now = appAudioCtx.currentTime;

    if (type === 'click') {
      osc.frequency.setValueAtTime(600, now);
      osc.frequency.exponentialRampToValueAtTime(800, now + 0.05);
      gain.gain.setValueAtTime(0.2, now);
      gain.gain.linearRampToValueAtTime(0.01, now + 0.05);
      osc.start(now);
      osc.stop(now + 0.05);
    } else if (type === 'violet') {
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(440, now);
      osc.frequency.exponentialRampToValueAtTime(880, now + 0.3);
      gain.gain.setValueAtTime(0.3, now);
      gain.gain.exponentialRampToValueAtTime(0.01, now + 0.4);
      osc.start(now);
      osc.stop(now + 0.4);
    }
  } catch(e) {}
}

// --- AUDIO PLAYBACK (read.mp5) ---
function toggleAudioPlayback() {
  const audioEl = document.getElementById('mainAudio');
  const visEl = document.getElementById('audioVisualizer');
  const playBtn = document.getElementById('playAudioBtn');
  if (!audioEl) return;

  initAudioCtx();
  if (audioEl.paused) {
    audioEl.play().then(() => {
      if (visEl) visEl.classList.add('playing');
      if (playBtn) {
        playBtn.textContent = '⏸ Pause read.mp5';
        playBtn.classList.add('active');
      }
    }).catch(err => {
      toggleAiVoiceNarration();
    });
  } else {
    audioEl.pause();
    if (visEl) visEl.classList.remove('playing');
    if (playBtn) {
      playBtn.textContent = '▶ Play read.mp5';
      playBtn.classList.remove('active');
    }
  }
}

function changeVolume(val) {
  const audioEl = document.getElementById('mainAudio');
  if (audioEl) audioEl.volume = parseFloat(val);
}

function toggleSoundFX() {
  sfxEnabled = !sfxEnabled;
  const btn = document.getElementById('sfxToggleBtn');
  if (btn) {
    if (sfxEnabled) {
      btn.textContent = '🔔 Sound FX: ON';
      btn.classList.add('active');
      playSynthSound('click');
    } else {
      btn.textContent = '🔕 Sound FX: OFF';
      btn.classList.remove('active');
    }
  }
}

function toggleAiVoiceNarration() {
  if ('speechSynthesis' in window) {
    const btn = document.getElementById('aiVoiceBtn');
    if (isVoiceNarrating) {
      window.speechSynthesis.cancel();
      isVoiceNarrating = false;
      if (btn) {
        btn.textContent = '🗣 AI Voice Narrator';
        btn.classList.remove('active');
      }
    } else {
      const text = "Welcome to Doctor Token, founded by Ali Ahmed. The decentralized healthcare verification and bio-mining protocol. Pranthy node address is 0x71C4B82A96f4e1950dE51A4D4C5e2c56a8F128e6. Violet Protocol vault address is 0x89F12A0b3456C19D40e4fA14917B4533C556D0B7. Minimum initial mining allocation is 50 Doctor Tokens.";
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.onend = () => {
        isVoiceNarrating = false;
        if (btn) {
          btn.textContent = '🗣 AI Voice Narrator';
          btn.classList.remove('active');
        }
      };
      window.speechSynthesis.speak(utterance);
      isVoiceNarrating = true;
      if (btn) {
        btn.textContent = '⏹ Stop Narrator';
        btn.classList.add('active');
      }
    }
  }
}

// Initialize CAPTCHA
async function loadCaptcha(targetSuffix = '') {
  try {
    const res = await fetch('/api/captcha');
    const data = await res.json();
    if (data.status === 'success') {
      currentCaptchaToken = data.token;
      
      const badgeLogin = document.getElementById('captcha-badge-login');
      const badgeSignup = document.getElementById('captcha-badge-signup');
      const tokenInputLogin = document.getElementById('captcha-token-login');
      const tokenInputSignup = document.getElementById('captcha-token-signup');

      if (badgeLogin) badgeLogin.textContent = data.question;
      if (badgeSignup) badgeSignup.textContent = data.question;
      if (tokenInputLogin) tokenInputLogin.value = data.token;
      if (tokenInputSignup) tokenInputSignup.value = data.token;
    }
  } catch (err) {
    console.error('Failed to load captcha:', err);
  }
}

// Modal controls
function openModal(tab = 'login') {
  const modal = document.getElementById('authModal');
  if (modal) {
    modal.classList.add('open');
    switchTab(tab);
    loadCaptcha();
    document.body.style.overflow = 'hidden';
  }
}

function closeModal() {
  const modal = document.getElementById('authModal');
  if (modal) {
    modal.classList.remove('open');
    document.body.style.overflow = '';
  }
}

function openVioletModal() {
  const vModal = document.getElementById('violetModal');
  if (vModal) {
    vModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
}

function closeVioletModal() {
  const vModal = document.getElementById('violetModal');
  if (vModal) {
    vModal.classList.remove('open');
    document.body.style.overflow = '';
  }
}

function switchTab(tab) {
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.form-tab').forEach(f => f.style.display = 'none');
  
  const activeTabBtn = document.getElementById('tab-' + tab);
  const activeForm = document.getElementById('form-' + tab);
  
  if (activeTabBtn) activeTabBtn.classList.add('active');
  if (activeForm) activeForm.style.display = 'block';
  loadCaptcha();
}

// Copy to clipboard helper
function copyAddress(address, btnElement) {
  navigator.clipboard.writeText(address).then(() => {
    const originalText = btnElement.innerText;
    btnElement.innerText = 'COPIED!';
    btnElement.style.background = '#00ff88';
    btnElement.style.color = '#000';
    setTimeout(() => {
      btnElement.innerText = originalText;
      btnElement.style.background = '';
      btnElement.style.color = '';
    }, 2000);
  }).catch(err => {
    prompt('Copy address manually:', address);
  });
}

// Authentication Handlers
async function handleLogin(e) {
  e.preventDefault();
  const identity = document.getElementById('login-identity').value.trim();
  const password = document.getElementById('login-password').value;
  const captchaAnswer = document.getElementById('login-captcha-answer').value.trim();
  const captchaToken = document.getElementById('captcha-token-login').value;
  const errorBox = document.getElementById('login-feedback');

  errorBox.style.display = 'none';

  try {
    const response = await fetch('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        identity: identity,
        password: password,
        captcha_token: captchaToken,
        captcha_answer: captchaAnswer
      })
    });
    const result = await response.json();

    if (result.status === 'success') {
      window.location.href = '/dashboard';
    } else {
      errorBox.textContent = result.message || 'Login failed.';
      errorBox.className = 'feedback-msg error';
      errorBox.style.display = 'block';
      loadCaptcha();
    }
  } catch (err) {
    errorBox.textContent = 'Network communication error. Please try again.';
    errorBox.className = 'feedback-msg error';
    errorBox.style.display = 'block';
  }
}

async function handleSignup(e) {
  e.preventDefault();
  const username = document.getElementById('signup-username').value.trim();
  const email = document.getElementById('signup-email').value.trim();
  const password = document.getElementById('signup-password').value;
  const walletInput = document.getElementById('signup-wallet');
  const wallet = walletInput ? walletInput.value.trim() : null;
  const captchaAnswer = document.getElementById('signup-captcha-answer').value.trim();
  const captchaToken = document.getElementById('captcha-token-signup').value;
  const errorBox = document.getElementById('signup-feedback');

  errorBox.style.display = 'none';

  try {
    const response = await fetch('/api/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: username,
        email: email,
        password: password,
        wallet_address: wallet,
        captcha_token: captchaToken,
        captcha_answer: captchaAnswer
      })
    });
    const result = await response.json();

    if (result.status === 'success') {
      window.location.href = '/dashboard';
    } else {
      errorBox.textContent = result.message || 'Sign up failed.';
      errorBox.className = 'feedback-msg error';
      errorBox.style.display = 'block';
      loadCaptcha();
    }
  } catch (err) {
    errorBox.textContent = 'Server communication error. Please try again.';
    errorBox.className = 'feedback-msg error';
    errorBox.style.display = 'block';
  }
}

async function handleLogout() {
  try {
    await fetch('/api/auth/logout', { method: 'POST' });
    window.location.href = '/';
  } catch (e) {
    window.location.href = '/';
  }
}

// Violet Protocol Allocation Claim
async function claimVioletAllocation() {
  const btn = document.getElementById('claimVioletBtn');
  const feedback = document.getElementById('violetModalFeedback');
  if (btn) btn.disabled = true;

  try {
    const res = await fetch('/api/violet/claim', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    const data = await res.json();
    if (feedback) {
      if (data.status === 'success') {
        feedback.className = 'feedback-msg success';
        feedback.textContent = data.message;
        const balEl = document.getElementById('user-balance-display');
        if (balEl) balEl.textContent = Number(data.new_balance).toFixed(2) + ' $DOCTOR';
      } else {
        feedback.className = 'feedback-msg error';
        feedback.textContent = data.message;
      }
      feedback.style.display = 'block';
    }
  } catch (err) {
    if (feedback) {
      feedback.className = 'feedback-msg error';
      feedback.textContent = 'Connection error claiming Violet Reserve allocation.';
      feedback.style.display = 'block';
    }
  } finally {
    if (btn) btn.disabled = false;
  }
}

// Simulator Calculator
function calcMine() {
  const hrEl = document.getElementById('hashrate');
  const priceEl = document.getElementById('tprice');
  if (!hrEl || !priceEl) return;

  const hr = parseFloat(hrEl.value);
  const price = parseFloat(priceEl.value);
  
  const hrDisp = document.getElementById('hrDisplay');
  const priceDisp = document.getElementById('priceDisplay');
  if (hrDisp) hrDisp.textContent = hr + ' MH/s';
  if (priceDisp) priceDisp.textContent = '$' + price.toFixed(4);

  const daily = (hr * 0.0214).toFixed(2);
  const monthly = (daily * 30).toFixed(1);
  const usd = (monthly * price).toFixed(2);

  const dailyEl = document.getElementById('daily');
  const monthlyEl = document.getElementById('monthly');
  const usdEl = document.getElementById('usd');

  if (dailyEl) dailyEl.textContent = daily + ' $DOC';
  if (monthlyEl) monthlyEl.textContent = monthly + ' $DOC';
  if (usdEl) usdEl.textContent = '$' + usd;
}

// Document Ready setup
document.addEventListener('DOMContentLoaded', () => {
  loadCaptcha();
  calcMine();

  // Close modals on escape key
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeModal();
      closeVioletModal();
    }
  });

  // Modal backdrop click
  window.addEventListener('click', (e) => {
    const authM = document.getElementById('authModal');
    const violetM = document.getElementById('violetModal');
    if (e.target === authM) closeModal();
    if (e.target === violetM) closeVioletModal();
  });
});

