import json
import streamlit as st
import streamlit.components.v1 as components

# Configuração da página
st.set_page_config(
    page_title="Street Runner",
    page_icon="🏃",
    layout="centered",
)

PRECOS_ESTILOS = {
    "Clássico": 0,
    "Esportivo": 25,
    "Ninja": 50,
}

PRECOS_ACESSORIOS = {
    "Nenhum": 0,
    "Boné": 15,
    "Faixa": 25,
    "Óculos": 40,
}

ESTILOS_SKIN = list(PRECOS_ESTILOS.keys())
ACESSORIOS_SKIN = list(PRECOS_ACESSORIOS.keys())

CORES_SKIN = {
    "Vermelho": {"body": "#ef4444", "accent": "#fecaca"},
    "Laranja": {"body": "#f97316", "accent": "#fed7aa"},
    "Amarelo": {"body": "#eab308", "accent": "#fef08a"},
    "Verde": {"body": "#10b981", "accent": "#a7f3d0"},
    "Azul": {"body": "#3b82f6", "accent": "#bfdbfe"},
    "Roxo": {"body": "#a855f7", "accent": "#e9d5ff"},
    "Rosa": {"body": "#ec4899", "accent": "#fbcfe8"},
    "Preto": {"body": "#1e293b", "accent": "#94a3b8"},
}

# --- SIDEBAR (Controles em Python) ---
st.sidebar.title("⚙️ Configurações do Jogo")

dificuldade = st.sidebar.selectbox(
    "Dificuldade",
    ["Fácil", "Normal", "Difícil"],
    index=1,
)

tema = st.sidebar.selectbox(
    "Tema Visual",
    ["Metrô Clássico", "Cyberpunk Neon", "Deserto Dourado"],
    index=0,
)

st.sidebar.markdown("---")
st.sidebar.subheader("🧥 Personalizar Skin (Preços)")

skin_estilo = st.sidebar.selectbox(
    "Estilo da Skin",
    ESTILOS_SKIN,
    format_func=lambda s: f"{s} ({'Grátis' if PRECOS_ESTILOS[s] == 0 else f'{PRECOS_ESTILOS[s]} 🪙'})",
    index=0,
)

skin_cor = st.sidebar.selectbox(
    "Cor Principal",
    list(CORES_SKIN.keys()),
    index=1,
)

skin_acessorio = st.sidebar.selectbox(
    "Acessório / Detalhe",
    ACESSORIOS_SKIN,
    format_func=lambda a: f"{a} ({'Grátis' if PRECOS_ACESSORIOS[a] == 0 else f'{PRECOS_ACESSORIOS[a]} 🪙'})",
    index=0,
)

# Mapeamento de parâmetros via Python (spawn mais frequente, aceleração gradativa, teto 2.5x)
config_dificuldade = {
    "Fácil": {"velocidade_base": 3.5, "aceleracao": 0.00018, "max_mult": 2.5, "spawn_ms": 1450},
    "Normal": {"velocidade_base": 4.8, "aceleracao": 0.00028, "max_mult": 2.5, "spawn_ms": 1220},
    "Difícil": {"velocidade_base": 6.5, "aceleracao": 0.00040, "max_mult": 2.5, "spawn_ms": 1000},
}[dificuldade]

config_tema = {
    "Metrô Clássico": {
        "bg": "#1e293b",
        "track": "#334155",
        "rail": "#94a3b8",
        "player": "#f97316",
        "train": "#ef4444",
        "barrier": "#eab308",
        "coin": "#facc15",
    },
    "Cyberpunk Neon": {
        "bg": "#090d16",
        "track": "#111827",
        "rail": "#06b6d4",
        "player": "#22d3ee",
        "train": "#ec4899",
        "barrier": "#a855f7",
        "coin": "#fde047",
    },
    "Deserto Dourado": {
        "bg": "#451a03",
        "track": "#78350f",
        "rail": "#fcd34d",
        "player": "#38bdf8",
        "train": "#991b1b",
        "barrier": "#fb923c",
        "coin": "#fef08a",
    },
}[tema]

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
### 🎮 Controles
- **Espaço** ou **Toque/Clique**: Iniciar na tela inicial
- **Toque/Clique**: Retomar quando pausado
- **Qualquer tecla** ou **Toque/Clique**: Reiniciar após colisão
- **H** ou **Botão Tela Inicial**: Voltar à tela inicial após colisão
- **⬅️ / ➡️** ou **A / D**: Trocar de trilho
- **⬆️** ou **W**: Pular (setas ▲▲ na barreira baixa ou dupla)
- **⬇️** ou **S**: Rolar (setas ▼▼ na barreira alta ou dupla)
- **P** ou **Esc**: Pausar / Retomar
"""
)

# --- TÍTULO ---
st.title("🏃 Street Runner")
st.caption(
    f"Dificuldade: **{dificuldade}** | Tema: **{tema}** | Skin: **{skin_estilo} ({skin_cor})**"
)

max_speed_val = round(config_dificuldade["velocidade_base"] * config_dificuldade["max_mult"], 4)

payload_json = json.dumps(
    {
        "baseSpeed": config_dificuldade["velocidade_base"],
        "accel": config_dificuldade["aceleracao"],
        "maxMult": config_dificuldade["max_mult"],
        "maxSpeed": max_speed_val,
        "spawnMs": config_dificuldade["spawn_ms"],
        "colors": config_tema,
        "skin": {
            "style": skin_estilo,
            "colorName": skin_cor,
            "body": CORES_SKIN[skin_cor]["body"],
            "accent": CORES_SKIN[skin_cor]["accent"],
            "accessory": skin_acessorio,
        },
        "skinOptions": {
            "styles": ESTILOS_SKIN,
            "colors": list(CORES_SKIN.keys()),
            "accessories": ACESSORIOS_SKIN,
            "stylePrices": PRECOS_ESTILOS,
            "accessoryPrices": PRECOS_ACESSORIOS,
            "palette": CORES_SKIN,
        },
    }
)

# --- ENGINE DO JOGO (HTML5 Canvas + JS injetado pelo Streamlit) ---
game_html = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', sans-serif; }
  body {
    display: flex;
    flex-direction: column;
    align-items: center;
    background: transparent;
    color: #fff;
    user-select: none;
  }
  #hud {
    width: 420px;
    display: flex;
    justify-content: space-between;
    gap: 6px;
    padding: 10px 12px;
    background: #0f172a;
    border-radius: 10px 10px 0 0;
    font-weight: bold;
    font-size: 13px;
    border: 2px solid #334155;
    border-bottom: none;
  }
  .stage {
    position: relative;
    width: 420px;
    height: 540px;
  }
  canvas {
    display: block;
    background: __BG_COLOR__;
    border: 2px solid #334155;
    border-radius: 0 0 10px 10px;
    cursor: pointer;
    touch-action: manipulation;
  }
  #start-overlay {
    position: absolute;
    inset: 0;
    background: rgba(15, 23, 42, 0.90);
    border: 2px solid #334155;
    border-radius: 0 0 10px 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 16px 20px;
    text-align: center;
    gap: 10px;
    z-index: 5;
    cursor: pointer;
  }
  #start-overlay.hidden {
    display: none;
  }
  .start-title {
    font-size: 26px;
    font-weight: 800;
    letter-spacing: 0.5px;
    color: #f8fafc;
  }
  .stats-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    justify-content: center;
  }
  .record-box {
    background: rgba(30, 41, 59, 0.95);
    border: 1px solid #475569;
    border-radius: 10px;
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 700;
    color: #fde047;
  }
  .skin-menu {
    width: 100%;
    max-width: 365px;
    background: rgba(15, 23, 42, 0.98);
    border: 1px solid #475569;
    border-radius: 12px;
    padding: 11px 13px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    cursor: default;
  }
  .skin-menu-title {
    font-size: 12px;
    font-weight: 700;
    color: #cbd5e1;
    text-transform: uppercase;
    letter-spacing: 0.6px;
  }
  .skin-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 13px;
  }
  .skin-row label {
    color: #e2e8f0;
    font-weight: 600;
    min-width: 68px;
    text-align: left;
  }
  .skin-row select {
    flex: 1;
    background: #1e293b;
    color: #fff;
    border: 1px solid #64748b;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }
  .shop-feedback {
    font-size: 12px;
    font-weight: 600;
    min-height: 16px;
    color: #94a3b8;
  }
  .shop-feedback.error {
    color: #f87171;
  }
  .shop-feedback.ok {
    color: #4ade80;
  }
  .press-key-hint {
    margin-top: 2px;
    padding: 7px 14px;
    border-radius: 999px;
    background: rgba(250, 204, 21, 0.14);
    border: 1px solid rgba(250, 204, 21, 0.5);
    color: #fde047;
    font-size: 13px;
    font-weight: 700;
    animation: pulseHint 1.4s ease-in-out infinite;
  }
  @keyframes pulseHint {
    0%, 100% { transform: scale(1); opacity: 0.92; }
    50% { transform: scale(1.03); opacity: 1; }
  }
  #gameover-overlay {
    position: absolute;
    inset: 0;
    background: rgba(15, 23, 42, 0.78);
    border: 2px solid #334155;
    border-radius: 0 0 10px 10px;
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 20px;
    text-align: center;
    gap: 12px;
    z-index: 6;
    cursor: pointer;
  }
  #gameover-overlay.visible {
    display: flex;
  }
  .go-title {
    font-size: 34px;
    font-weight: 800;
    color: #fff;
  }
  .go-score {
    font-size: 18px;
    font-weight: 600;
    color: #f8fafc;
  }
  .go-hint {
    font-size: 14px;
    color: #94a3b8;
  }
  .go-home-btn {
    margin-top: 6px;
    background: #1e293b;
    color: #fde047;
    border: 1px solid #eab308;
    padding: 9px 18px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
  }
  .go-home-btn:hover {
    background: #334155;
  }
  .controls-row {
    margin-top: 10px;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 8px;
  }
  .btn {
    background: #1e293b;
    color: #fff;
    border: 1px solid #475569;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: bold;
    cursor: pointer;
  }
  .btn:hover { background: #334155; }
  .btn-pause.active {
    background: #eab308;
    color: #0f172a;
    border-color: #fde047;
  }
</style>
</head>
<body>
  <div id="hud">
    <span>🏆 <span id="score">0</span></span>
    <span>🪙 <span id="coins">0</span></span>
    <span>⚡ <span id="speed-mult">1.0x</span></span>
    <span>🥇 <span id="highscore">0</span></span>
  </div>

  <div class="stage">
    <canvas id="game" width="420" height="540"></canvas>

    <div id="start-overlay">
      <div class="start-title">🏃 STREET RUNNER</div>
      <div class="stats-row">
        <div class="record-box">🥇 Recorde: <span id="start-highscore">0</span></div>
        <div class="record-box">🪙 Saldo: <span id="wallet-coins">0</span></div>
      </div>

      <div class="skin-menu" onclick="event.stopPropagation()">
        <div class="skin-menu-title">Loja & Personalização de Skin</div>
        <div class="skin-row">
          <label for="skin-style-select">Estilo</label>
          <select id="skin-style-select" onchange="handleStyleChange()"></select>
        </div>
        <div class="skin-row">
          <label for="skin-color-select">Cor</label>
          <select id="skin-color-select" onchange="handleColorChange()"></select>
        </div>
        <div class="skin-row">
          <label for="skin-acc-select">Acessório</label>
          <select id="skin-acc-select" onchange="handleAccessoryChange()"></select>
        </div>
        <div id="shop-feedback" class="shop-feedback">Compras e roupas equipadas ficam salvas.</div>
      </div>

      <div class="press-key-hint">Aperte ESPAÇO ou toque na tela para iniciar</div>
    </div>

    <div id="gameover-overlay">
      <div class="go-title">GAME OVER</div>
      <div class="go-score">Pontuação: <span id="go-score-value">0</span></div>
      <div class="go-hint">Toque na tela ou aperte qualquer tecla</div>
      <button class="go-home-btn" onclick="event.stopPropagation(); goToHome();">🏠 Tela Inicial</button>
    </div>
  </div>

  <div class="controls-row">
    <button class="btn" onclick="moveLeft()">⬅️</button>
    <button class="btn" onclick="jump()">⬆️ Pular</button>
    <button class="btn" onclick="slide()">⬇️ Rolar</button>
    <button class="btn" onclick="moveRight()">➡️</button>
    <button id="pause-btn" class="btn btn-pause" onclick="togglePause()">⏸️ Pausar</button>
  </div>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

const scoreEl = document.getElementById("score");
const coinsEl = document.getElementById("coins");
const speedMultEl = document.getElementById("speed-mult");
const highscoreEl = document.getElementById("highscore");
const startHighscoreEl = document.getElementById("start-highscore");
const walletCoinsEl = document.getElementById("wallet-coins");
const shopFeedbackEl = document.getElementById("shop-feedback");
const startOverlay = document.getElementById("start-overlay");
const gameoverOverlay = document.getElementById("gameover-overlay");
const goScoreValueEl = document.getElementById("go-score-value");
const pauseBtn = document.getElementById("pause-btn");

const styleSelect = document.getElementById("skin-style-select");
const colorSelect = document.getElementById("skin-color-select");
const accSelect = document.getElementById("skin-acc-select");

const CONFIG = __CONFIG_JSON__;
const STYLE_PRICES = CONFIG.skinOptions.stylePrices || { "Clássico": 0, "Esportivo": 25, "Ninja": 50 };
const ACC_PRICES = CONFIG.skinOptions.accessoryPrices || { "Nenhum": 0, "Boné": 15, "Faixa": 25, "Óculos": 40 };

let walletCoins = Number(localStorage.getItem("street_runner_wallet") || 0);
let unlockedStyles = JSON.parse(localStorage.getItem("street_runner_unlocked_styles") || '["Clássico"]');
let unlockedAccessories = JSON.parse(localStorage.getItem("street_runner_unlocked_acc") || '["Nenhum"]');
let savedEquippedSkin = JSON.parse(localStorage.getItem("street_runner_equipped_skin") || "null");

for (const [k, price] of Object.entries(STYLE_PRICES)) {
  if (price === 0 && !unlockedStyles.includes(k)) unlockedStyles.push(k);
}
for (const [k, price] of Object.entries(ACC_PRICES)) {
  if (price === 0 && !unlockedAccessories.includes(k)) unlockedAccessories.push(k);
}

const SKIN = savedEquippedSkin ? { ...CONFIG.skin, ...savedEquippedSkin } : { ...CONFIG.skin };
if (!unlockedStyles.includes(SKIN.style)) SKIN.style = "Clássico";
if (!unlockedAccessories.includes(SKIN.accessory)) SKIN.accessory = "Nenhum";
if (!CONFIG.skinOptions.colors.includes(SKIN.colorName)) SKIN.colorName = CONFIG.skin.colorName;

function saveShopState() {
  localStorage.setItem("street_runner_wallet", String(walletCoins));
  localStorage.setItem("street_runner_unlocked_styles", JSON.stringify(unlockedStyles));
  localStorage.setItem("street_runner_unlocked_acc", JSON.stringify(unlockedAccessories));
  localStorage.setItem("street_runner_equipped_skin", JSON.stringify({
    style: SKIN.style,
    colorName: SKIN.colorName,
    body: SKIN.body,
    accent: SKIN.accent,
    accessory: SKIN.accessory
  }));
}

function setFeedback(msg, type = "") {
  shopFeedbackEl.textContent = msg;
  shopFeedbackEl.className = "shop-feedback" + (type ? " " + type : "");
}

function renderShopSelects() {
  walletCoinsEl.textContent = String(walletCoins);

  styleSelect.innerHTML = "";
  for (const stName of CONFIG.skinOptions.styles) {
    const price = STYLE_PRICES[stName] ?? 0;
    const owned = unlockedStyles.includes(stName);
    const opt = document.createElement("option");
    opt.value = stName;
    if (owned) {
      opt.textContent = price === 0 ? `${stName} (Grátis)` : `${stName} (Comprado)`;
    } else {
      opt.textContent = `${stName} - ${price} 🪙`;
    }
    styleSelect.appendChild(opt);
  }
  styleSelect.value = SKIN.style;

  colorSelect.innerHTML = "";
  for (const cName of CONFIG.skinOptions.colors) {
    const opt = document.createElement("option");
    opt.value = cName;
    opt.textContent = cName;
    colorSelect.appendChild(opt);
  }
  colorSelect.value = SKIN.colorName;

  accSelect.innerHTML = "";
  for (const aName of CONFIG.skinOptions.accessories) {
    const price = ACC_PRICES[aName] ?? 0;
    const owned = unlockedAccessories.includes(aName);
    const opt = document.createElement("option");
    opt.value = aName;
    if (owned) {
      opt.textContent = price === 0 ? `${aName} (Grátis)` : `${aName} (Comprado)`;
    } else {
      opt.textContent = `${aName} - ${price} 🪙`;
    }
    accSelect.appendChild(opt);
  }
  accSelect.value = SKIN.accessory;
}

function applyColorToSkin() {
  const pal = CONFIG.skinOptions.palette[SKIN.colorName] || {
    body: CONFIG.colors.player,
    accent: "#fed7aa"
  };
  SKIN.body = pal.body;
  SKIN.accent = pal.accent;
}

function handleStyleChange() {
  const chosen = styleSelect.value;
  if (unlockedStyles.includes(chosen)) {
    SKIN.style = chosen;
    saveShopState();
    setFeedback(`Estilo "${chosen}" equipado e salvo.`, "ok");
    renderShopSelects();
    return;
  }
  const price = STYLE_PRICES[chosen] ?? 0;
  if (walletCoins >= price) {
    walletCoins -= price;
    unlockedStyles.push(chosen);
    SKIN.style = chosen;
    saveShopState();
    renderShopSelects();
    setFeedback(`Comprou e equipou "${chosen}" por ${price} 🪙!`, "ok");
  } else {
    const falta = price - walletCoins;
    styleSelect.value = SKIN.style;
    setFeedback(`Moedas insuficientes para "${chosen}" (faltam ${falta} 🪙).`, "error");
  }
}

function handleColorChange() {
  SKIN.colorName = colorSelect.value;
  applyColorToSkin();
  saveShopState();
  setFeedback(`Cor "${SKIN.colorName}" equipada e salva.`, "ok");
}

function handleAccessoryChange() {
  const chosen = accSelect.value;
  if (unlockedAccessories.includes(chosen)) {
    SKIN.accessory = chosen;
    saveShopState();
    setFeedback(chosen === "Nenhum" ? "Acessório removido e salvo." : `Acessório "${chosen}" equipado e salvo.`, "ok");
    renderShopSelects();
    return;
  }
  const price = ACC_PRICES[chosen] ?? 0;
  if (walletCoins >= price) {
    walletCoins -= price;
    unlockedAccessories.push(chosen);
    SKIN.accessory = chosen;
    saveShopState();
    renderShopSelects();
    setFeedback(`Comprou e equipou "${chosen}" por ${price} 🪙!`, "ok");
  } else {
    const falta = price - walletCoins;
    accSelect.value = SKIN.accessory;
    setFeedback(`Moedas insuficientes para "${chosen}" (faltam ${falta} 🪙).`, "error");
  }
}

applyColorToSkin();
saveShopState();
renderShopSelects();

const LANE_WIDTH = 100;
const TRACK_LEFT = (canvas.width - LANE_WIDTH * 3) / 2;
const LANE_CENTERS = [
  TRACK_LEFT + LANE_WIDTH * 0.5,
  TRACK_LEFT + LANE_WIDTH * 1.5,
  TRACK_LEFT + LANE_WIDTH * 2.5
];

const OBSTACLE_CATEGORIES = {
  car: "blocking",
  bike: "blocking",
  truck: "blocking",
  low_barrier: "passable",
  high_barrier: "passable",
  hybrid_barrier: "passable"
};

let highscore = Number(localStorage.getItem("street_runner_highscore") || localStorage.getItem("subway_py_highscore") || 0);
highscoreEl.textContent = highscore;
startHighscoreEl.textContent = highscore;

let state;
let lastFrameTime = performance.now();

function getCurrentSpeedMultiplier() {
  const mult = state.speed / CONFIG.baseSpeed;
  return Math.min(CONFIG.maxMult || 2.5, mult);
}

function updatePauseButton() {
  if (state && state.paused) {
    pauseBtn.textContent = "▶️ Retomar";
    pauseBtn.classList.add("active");
  } else {
    pauseBtn.textContent = "⏸️ Pausar";
    pauseBtn.classList.remove("active");
  }
}

function togglePause() {
  if (!state || !state.started || state.gameOver) return;
  state.paused = !state.paused;
  updatePauseButton();
}

function startGame() {
  if (!state) return;
  if (!unlockedStyles.includes(SKIN.style)) SKIN.style = "Clássico";
  if (!unlockedAccessories.includes(SKIN.accessory)) SKIN.accessory = "Nenhum";
  saveShopState();
  state.started = true;
  state.paused = false;
  state.gameOver = false;
  startOverlay.classList.add("hidden");
  gameoverOverlay.classList.remove("visible");
  updatePauseButton();
}

function goToHome() {
  resetGame(true);
}

function resetGame(keepOverlay = false) {
  state = {
    started: !keepOverlay,
    running: true,
    paused: false,
    gameOver: false,
    speed: CONFIG.baseSpeed,
    score: 0,
    coins: 0,
    trackOffset: 0,
    lastSpawn: performance.now(),
    lastCoinSpawn: performance.now(),
    obstacles: [],
    coinItems: [],
    particles: [],
    player: {
      lane: 1,
      x: LANE_CENTERS[1],
      baseY: canvas.height - 95,
      y: canvas.height - 95,
      jumpHeight: 0,
      width: 44,
      height: 54,
      jumping: false,
      jumpTimer: 0,
      jumpDuration: 38,
      sliding: false,
      slideTimer: 0,
      slideDuration: 36,
      runPhase: 0
    }
  };
  scoreEl.textContent = "0";
  coinsEl.textContent = "0";
  speedMultEl.textContent = "1.0x";
  startHighscoreEl.textContent = highscore;
  renderShopSelects();
  gameoverOverlay.classList.remove("visible");
  if (keepOverlay) {
    startOverlay.classList.remove("hidden");
  } else {
    startOverlay.classList.add("hidden");
  }
  updatePauseButton();
}

function spawnActionParticles(type) {
  const p = state.player;
  if (type === "jump") {
    for (let i = 0; i < 8; i++) {
      state.particles.push({
        x: p.x + (Math.random() - 0.5) * 28,
        y: p.baseY + 22,
        vx: (Math.random() - 0.5) * 3.5,
        vy: Math.random() * 1.5 + 0.5,
        r: Math.random() * 4 + 2,
        alpha: 0.75,
        color: "rgba(255,255,255,0.8)"
      });
    }
  } else if (type === "slide") {
    for (let i = 0; i < 10; i++) {
      state.particles.push({
        x: p.x + (Math.random() - 0.5) * 24,
        y: p.baseY + 18 + (Math.random() - 0.5) * 8,
        vx: (Math.random() - 0.5) * 2.5,
        vy: Math.random() * 2 + 1.2,
        r: Math.random() * 4.5 + 2.5,
        alpha: 0.7,
        color: "rgba(226,232,240,0.75)"
      });
    }
  }
}

function moveLeft() {
  if (!state.started || state.paused || state.gameOver) return;
  if (state.player.lane > 0) state.player.lane--;
}
function moveRight() {
  if (!state.started || state.paused || state.gameOver) return;
  if (state.player.lane < 2) state.player.lane++;
}
function jump() {
  if (!state.started || state.paused || state.gameOver) return;
  if (!state.player.jumping) {
    state.player.jumping = true;
    state.player.sliding = false;
    state.player.jumpTimer = state.player.jumpDuration;
    spawnActionParticles("jump");
  }
}
function slide() {
  if (!state.started || state.paused || state.gameOver) return;
  if (!state.player.sliding) {
    state.player.sliding = true;
    state.player.jumping = false;
    state.player.slideTimer = state.player.slideDuration;
    spawnActionParticles("slide");
  }
}

const IGNORED_RESTART_KEYS = new Set(["Shift", "Control", "Alt", "Meta"]);

window.addEventListener("keydown", (e) => {
  if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", " "].includes(e.key)) {
    e.preventDefault();
  }
  if (!state.started) {
    if (e.key === " ") {
      startGame();
    }
    return;
  }
  if (state.gameOver) {
    if (e.key === "h" || e.key === "H") {
      goToHome();
      return;
    }
    if (!IGNORED_RESTART_KEYS.has(e.key)) {
      resetGame(false);
    }
    return;
  }
  if (e.key === "p" || e.key === "P" || e.key === "Escape") {
    togglePause();
    return;
  }
  if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") moveLeft();
  if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") moveRight();
  if (e.key === "ArrowUp" || e.key === "w" || e.key === "W") jump();
  if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") slide();
});

function handleScreenTapOrClick() {
  if (!state.started) {
    startGame();
  } else if (state.gameOver) {
    resetGame(false);
  } else if (state.paused) {
    togglePause();
  }
}

startOverlay.addEventListener("click", handleScreenTapOrClick);
gameoverOverlay.addEventListener("click", handleScreenTapOrClick);
canvas.addEventListener("click", handleScreenTapOrClick);

function buildObstacleSpec(type) {
  if (type === "truck") {
    return { type: "truck", category: "blocking", w: 72, h: 136, movingSpeed: 0 };
  }
  if (type === "car") {
    return { type: "car", category: "blocking", w: 64, h: 104, movingSpeed: 0 };
  }
  if (type === "bike") {
    return { type: "bike", category: "blocking", w: 36, h: 68, movingSpeed: 2.9 };
  }
  if (type === "low_barrier") {
    return { type: "low_barrier", category: "passable", w: 72, h: 28, movingSpeed: 0 };
  }
  if (type === "high_barrier") {
    return { type: "high_barrier", category: "passable", w: 76, h: 36, movingSpeed: 0 };
  }
  return { type: "hybrid_barrier", category: "passable", w: 76, h: 44, movingSpeed: 0 };
}

function pickBlockingType(hasAnyHeavyOnScreen) {
  const r = Math.random();
  if (hasAnyHeavyOnScreen) {
    return r < 0.55 ? "car" : "truck";
  }
  if (r < 0.42) return "car";
  if (r < 0.76) return "truck";
  return "bike";
}

function pickPassableType() {
  const r = Math.random();
  if (r < 0.36) return "low_barrier";
  if (r < 0.72) return "high_barrier";
  return "hybrid_barrier";
}

function spawnObstacleWave() {
  const waveCount = Math.random() < 0.65 ? 2 : 1;
  const availableLanes = [0, 1, 2].sort(() => Math.random() - 0.5).slice(0, waveCount);

  const blockingOnScreen = state.obstacles.filter(
    (o) => OBSTACLE_CATEGORIES[o.type] === "blocking" && o.y < canvas.height * 0.65
  ).length;
  const hasAnyHeavyOnScreen = state.obstacles.some(
    (o) => (o.type === "car" || o.type === "truck") && o.y < canvas.height * 0.75
  );

  let blockingAddedInWave = 0;
  let bikeInWave = false;

  for (const lane of availableLanes) {
    const tooCloseInLane = state.obstacles.some(
      (o) => o.lane === lane && o.y < 140
    );
    if (tooCloseInLane) continue;

    const totalBlocking = blockingOnScreen + blockingAddedInWave;
    const canPickBlocking = totalBlocking < 2;

    const wantBlocking = canPickBlocking && Math.random() < 0.58;
    let chosenType = wantBlocking
      ? pickBlockingType(hasAnyHeavyOnScreen || blockingAddedInWave > 0)
      : pickPassableType();

    if (chosenType === "bike") {
      if (hasAnyHeavyOnScreen || blockingAddedInWave > 0 || bikeInWave) {
        chosenType = Math.random() < 0.5 ? "car" : "truck";
      }
    }
    if ((chosenType === "car" || chosenType === "truck") && bikeInWave) {
      chosenType = pickPassableType();
    }

    const spec = buildObstacleSpec(chosenType);
    const spawnY = -spec.h - 24 - Math.floor(Math.random() * 24);

    const rowBlockingCount = state.obstacles.filter(
      (o) =>
        OBSTACLE_CATEGORIES[o.type] === "blocking" &&
        Math.abs((o.y + o.h / 2) - (spawnY + spec.h / 2)) < 150
    ).length + blockingAddedInWave;

    let finalSpec = spec;
    if (spec.category === "blocking" && rowBlockingCount >= 2) {
      finalSpec = buildObstacleSpec(pickPassableType());
    }

    if (finalSpec.category === "blocking") {
      blockingAddedInWave++;
      if (finalSpec.type === "bike") bikeInWave = true;
    }

    state.obstacles.push({
      lane,
      type: finalSpec.type,
      category: finalSpec.category,
      movingSpeed: finalSpec.movingSpeed,
      x: LANE_CENTERS[lane],
      y: -finalSpec.h - 24,
      w: finalSpec.w,
      h: finalSpec.h
    });
  }
}

function isCoinPositionSafe(lane, coinY, coinR) {
  for (const o of state.obstacles) {
    if (o.lane !== lane) continue;

    if (o.type === "car" || o.type === "truck" || o.type === "bike") {
      const marginTop = o.type === "bike" ? 190 : (o.type === "truck" ? 115 : 95);
      const marginBottom = o.type === "bike" ? 130 : (o.type === "truck" ? 105 : 85);
      const zoneTop = o.y - marginTop;
      const zoneBottom = o.y + o.h + marginBottom;
      if (coinY + coinR > zoneTop && coinY - coinR < zoneBottom) {
        return false;
      }
    } else {
      const zoneTop = o.y - 55;
      const zoneBottom = o.y + o.h + 55;
      if (coinY + coinR > zoneTop && coinY - coinR < zoneBottom) {
        return false;
      }
    }
  }
  return true;
}

function spawnCoinLine() {
  const candidateLanes = [0, 1, 2].sort(() => Math.random() - 0.5);
  const coinR = 11;

  for (const lane of candidateLanes) {
    const lineItems = [];
    let allSafe = true;

    for (let i = 0; i < 4; i++) {
      const coinY = -30 - i * 44;
      if (!isCoinPositionSafe(lane, coinY, coinR)) {
        allSafe = false;
        break;
      }
      lineItems.push({
        lane,
        x: LANE_CENTERS[lane],
        y: coinY,
        r: coinR
      });
    }

    if (allSafe && lineItems.length > 0) {
      state.coinItems.push(...lineItems);
      return;
    }
  }
}

function update(now, deltaMs) {
  if (!state.started || state.gameOver || state.paused) {
    state.lastSpawn += deltaMs;
    state.lastCoinSpawn += deltaMs;
    return;
  }

  if (state.speed < CONFIG.maxSpeed) {
    const frameFactor = Math.min(2.0, Math.max(0.25, deltaMs / 16.667));
    state.speed = Math.min(CONFIG.maxSpeed, state.speed + CONFIG.accel * frameFactor);
  }

  state.score += state.speed * 0.08;
  state.trackOffset = (state.trackOffset + state.speed) % 60;

  const p = state.player;
  const targetX = LANE_CENTERS[p.lane];
  p.x += (targetX - p.x) * 0.25;
  p.runPhase += state.speed * 0.06;

  if (p.jumping) {
    p.jumpTimer--;
    const progress = 1 - (p.jumpTimer / p.jumpDuration);
    const arc = Math.sin(progress * Math.PI);
    p.jumpHeight = arc * 42;
    p.y = p.baseY - p.jumpHeight;
    if (p.jumpTimer <= 0) {
      p.jumping = false;
      p.jumpHeight = 0;
      p.y = p.baseY;
    }
  } else {
    p.jumpHeight = 0;
    p.y = p.baseY + (p.sliding ? 10 : 0);
  }

  if (p.sliding) {
    p.slideTimer--;
    if (p.slideTimer % 4 === 0) {
      spawnActionParticles("slide");
    }
    if (p.slideTimer <= 0) {
      p.sliding = false;
      p.y = p.baseY;
    }
  }

  for (let i = state.particles.length - 1; i >= 0; i--) {
    const pt = state.particles[i];
    pt.x += pt.vx;
    pt.y += pt.vy + state.speed * 0.35;
    pt.alpha -= 0.035;
    pt.r *= 0.97;
    if (pt.alpha <= 0) state.particles.splice(i, 1);
  }

  const spawnInterval = Math.max(620, CONFIG.spawnMs - state.speed * 14);
  if (now - state.lastSpawn > spawnInterval) {
    spawnObstacleWave();
    state.lastSpawn = now;
  }
  if (now - state.lastCoinSpawn > 1800) {
    spawnCoinLine();
    state.lastCoinSpawn = now;
  }

  const pLeft = p.x - p.width / 2 + 6;
  const pRight = p.x + p.width / 2 - 6;
  const pTop = p.y - p.height / 2 + 6;
  const pBottom = p.y + p.height / 2 - 6;

  for (let i = state.obstacles.length - 1; i >= 0; i--) {
    const o = state.obstacles[i];
    o.y += state.speed + (o.movingSpeed || 0);

    const oLeft = o.x - o.w / 2;
    const oRight = o.x + o.w / 2;
    const oTop = o.y;
    const oBottom = o.y + o.h;

    const hitX = pRight > oLeft && pLeft < oRight;
    const hitY = pBottom > oTop && pTop < oBottom;

    if (hitX && hitY) {
      const dodgedLow = o.type === "low_barrier" && p.jumping;
      const dodgedHigh = o.type === "high_barrier" && p.sliding;
      const dodgedHybrid = o.type === "hybrid_barrier" && (p.jumping || p.sliding);
      if (!dodgedLow && !dodgedHigh && !dodgedHybrid) {
        state.gameOver = true;
        updatePauseButton();
        saveShopState();
        const finalScore = Math.floor(state.score);
        goScoreValueEl.textContent = String(finalScore);
        gameoverOverlay.classList.add("visible");
        if (finalScore > highscore) {
          highscore = finalScore;
          localStorage.setItem("street_runner_highscore", String(highscore));
          highscoreEl.textContent = highscore;
          startHighscoreEl.textContent = highscore;
        }
      }
    }

    if (o.y > canvas.height + 50) state.obstacles.splice(i, 1);
  }

  for (let i = state.coinItems.length - 1; i >= 0; i--) {
    const c = state.coinItems[i];
    c.y += state.speed;

    let blockedByTraffic = false;
    for (const o of state.obstacles) {
      if ((o.type === "car" || o.type === "truck" || o.type === "bike") && o.lane === c.lane) {
        const hitCoin =
          Math.abs(c.x - o.x) < o.w / 2 + c.r &&
          c.y + c.r > o.y &&
          c.y - c.r < o.y + o.h;
        if (hitCoin) {
          blockedByTraffic = true;
          break;
        }
      }
    }

    if (blockedByTraffic) {
      state.coinItems.splice(i, 1);
      continue;
    }

    const dist = Math.hypot(c.x - p.x, c.y - p.y);
    if (dist < 32) {
      state.coins++;
      walletCoins++;
      state.score += 10;
      saveShopState();
      walletCoinsEl.textContent = String(walletCoins);
      state.coinItems.splice(i, 1);
      continue;
    }
    if (c.y > canvas.height + 30) state.coinItems.splice(i, 1);
  }

  scoreEl.textContent = Math.floor(state.score);
  coinsEl.textContent = state.coins;
  speedMultEl.textContent = getCurrentSpeedMultiplier().toFixed(1) + "x";
}

function drawUpArrow(x, y, size, color) {
  ctx.save();
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(x, y - size);
  ctx.lineTo(x + size * 0.9, y + size * 0.65);
  ctx.lineTo(x - size * 0.9, y + size * 0.65);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawDownArrow(x, y, size, color) {
  ctx.save();
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(x, y + size);
  ctx.lineTo(x + size * 0.9, y - size * 0.65);
  ctx.lineTo(x - size * 0.9, y - size * 0.65);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawPlayerSkin(headY) {
  const activeStyle = unlockedStyles.includes(SKIN.style) ? SKIN.style : "Clássico";
  const activeAcc = unlockedAccessories.includes(SKIN.accessory) ? SKIN.accessory : "Nenhum";
  const headColor = activeStyle === "Ninja" ? "#1e293b" : "#fde68a";

  ctx.fillStyle = SKIN.body;
  if (activeStyle === "Esportivo") {
    ctx.beginPath();
    ctx.roundRect(-19, -18, 38, 38, 6);
    ctx.fill();
    ctx.fillStyle = SKIN.accent;
    ctx.fillRect(-19, -6, 38, 6);
  } else if (activeStyle === "Ninja") {
    ctx.fillStyle = "#0f172a";
    ctx.fillRect(-17, -18, 34, 38);
    ctx.fillStyle = SKIN.body;
    ctx.fillRect(-17, 4, 34, 6);
  } else {
    ctx.fillRect(-18, -18, 36, 38);
  }

  ctx.fillStyle = headColor;
  ctx.beginPath();
  ctx.arc(0, headY, 12, 0, Math.PI * 2);
  ctx.fill();

  if (activeAcc === "Boné") {
    ctx.fillStyle = SKIN.accent;
    ctx.beginPath();
    ctx.arc(0, headY - 3, 12, Math.PI, Math.PI * 2);
    ctx.fill();
    ctx.fillRect(-10, headY - 4, 24, 4);
  } else if (activeAcc === "Faixa") {
    ctx.fillStyle = SKIN.body;
    ctx.fillRect(-12, headY - 5, 24, 5);
  } else if (activeAcc === "Óculos") {
    ctx.fillStyle = "#0f172a";
    ctx.fillRect(-9, headY - 2, 8, 5);
    ctx.fillRect(1, headY - 2, 8, 5);
    ctx.fillRect(-1, headY - 1, 2, 2);
  }
}

function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = CONFIG.colors.track;
  ctx.fillRect(TRACK_LEFT, 0, LANE_WIDTH * 3, canvas.height);

  ctx.strokeStyle = CONFIG.colors.rail;
  ctx.lineWidth = 3;
  for (let i = 0; i <= 3; i++) {
    const x = TRACK_LEFT + i * LANE_WIDTH;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, canvas.height);
    ctx.stroke();
  }

  ctx.fillStyle = "rgba(255,255,255,0.12)";
  for (let y = state.trackOffset - 60; y < canvas.height; y += 60) {
    ctx.fillRect(TRACK_LEFT + 10, y, LANE_WIDTH * 3 - 20, 8);
  }

  for (const c of state.coinItems) {
    ctx.beginPath();
    ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2);
    ctx.fillStyle = CONFIG.colors.coin;
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#b45309";
    ctx.stroke();
  }

  for (const o of state.obstacles) {
    if (o.type === "truck") {
      ctx.fillStyle = "#e2e8f0";
      ctx.fillRect(o.x - o.w / 2 + 2, o.y, o.w - 4, o.h - 34);
      ctx.strokeStyle = "#475569";
      ctx.lineWidth = 2;
      ctx.strokeRect(o.x - o.w / 2 + 2, o.y, o.w - 4, o.h - 34);

      ctx.fillStyle = CONFIG.colors.train;
      ctx.fillRect(o.x - o.w / 2 + 6, o.y + 24, o.w - 12, 12);

      ctx.fillStyle = CONFIG.colors.train;
      ctx.fillRect(o.x - o.w / 2, o.y + o.h - 34, o.w, 34);

      ctx.fillStyle = "#0f172a";
      ctx.fillRect(o.x - o.w / 2 + 8, o.y + o.h - 28, o.w - 16, 12);
      ctx.fillStyle = "#fde047";
      ctx.fillRect(o.x - o.w / 2 + 7, o.y + o.h - 10, 14, 6);
      ctx.fillRect(o.x + o.w / 2 - 21, o.y + o.h - 10, 14, 6);
    } else if (o.type === "car") {
      ctx.fillStyle = CONFIG.colors.train;
      ctx.fillRect(o.x - o.w / 2, o.y, o.w, o.h);

      ctx.fillStyle = "#0f172a";
      ctx.fillRect(o.x - o.w / 2 + 8, o.y + 16, o.w - 16, 18);
      ctx.fillStyle = "rgba(255,255,255,0.16)";
      ctx.fillRect(o.x - o.w / 2 + 10, o.y + 38, o.w - 20, 38);

      ctx.fillStyle = "#fde047";
      ctx.fillRect(o.x - o.w / 2 + 8, o.y + o.h - 12, 14, 7);
      ctx.fillRect(o.x + o.w / 2 - 22, o.y + o.h - 12, 14, 7);
    } else if (o.type === "bike") {
      ctx.fillStyle = CONFIG.colors.train;
      ctx.beginPath();
      ctx.roundRect(o.x - o.w / 2 + 5, o.y + 8, o.w - 10, o.h - 14, 8);
      ctx.fill();

      ctx.strokeStyle = "#f8fafc";
      ctx.lineWidth = 4;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(o.x - o.w / 2 - 2, o.y + o.h - 18);
      ctx.lineTo(o.x + o.w / 2 + 2, o.y + o.h - 18);
      ctx.stroke();

      ctx.fillStyle = "#fef08a";
      ctx.beginPath();
      ctx.arc(o.x, o.y + o.h - 6, 5, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = "#fef08a";
      ctx.lineWidth = 2;
      ctx.strokeRect(o.x - o.w / 2 + 3, o.y + 6, o.w - 6, o.h - 10);
      drawDownArrow(o.x, o.y + 22, 5.5, "#fef08a");
      drawDownArrow(o.x, o.y + 34, 5.5, "#fef08a");
    } else if (o.type === "low_barrier") {
      ctx.fillStyle = CONFIG.colors.barrier;
      ctx.fillRect(o.x - o.w / 2, o.y, o.w, o.h);
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 2;
      ctx.strokeRect(o.x - o.w / 2, o.y, o.w, o.h);

      drawUpArrow(o.x - 14, o.y + o.h / 2, 7, "#0f172a");
      drawUpArrow(o.x + 14, o.y + o.h / 2, 7, "#0f172a");
    } else if (o.type === "high_barrier") {
      ctx.fillStyle = CONFIG.colors.barrier;
      ctx.fillRect(o.x - o.w / 2, o.y, o.w, o.h * 0.65);

      ctx.fillRect(o.x - o.w / 2, o.y + o.h * 0.65, 8, o.h * 0.35);
      ctx.fillRect(o.x + o.w / 2 - 8, o.y + o.h * 0.65, 8, o.h * 0.35);

      ctx.save();
      ctx.setLineDash([4, 3]);
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(o.x - o.w / 2 + 10, o.y + o.h * 0.65, o.w - 20, o.h * 0.35);
      ctx.restore();

      drawDownArrow(o.x - 14, o.y + o.h * 0.33, 7, "#0f172a");
      drawDownArrow(o.x + 14, o.y + o.h * 0.33, 7, "#0f172a");
    } else if (o.type === "hybrid_barrier") {
      ctx.fillStyle = CONFIG.colors.barrier;
      ctx.fillRect(o.x - o.w / 2, o.y, o.w, 16);
      ctx.fillRect(o.x - o.w / 2, o.y + o.h - 14, o.w, 14);

      ctx.fillRect(o.x - o.w / 2, o.y + 16, 7, o.h - 30);
      ctx.fillRect(o.x + o.w / 2 - 7, o.y + 16, 7, o.h - 30);

      ctx.fillStyle = "rgba(255,255,255,0.16)";
      ctx.fillRect(o.x - o.w / 2 + 9, o.y + 16, o.w - 18, o.h - 30);

      drawUpArrow(o.x, o.y + 8, 6, "#0f172a");
      drawDownArrow(o.x, o.y + o.h - 7, 6, "#0f172a");
    }
  }

  for (const pt of state.particles) {
    ctx.save();
    ctx.globalAlpha = Math.max(0, pt.alpha);
    ctx.fillStyle = pt.color;
    ctx.beginPath();
    ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  const p = state.player;

  const jumpRatio = Math.min(1, p.jumpHeight / 42);
  const shadowScaleX = p.sliding ? 1.35 : 1 - jumpRatio * 0.45;
  const shadowScaleY = p.sliding ? 0.85 : 1 - jumpRatio * 0.45;
  const shadowAlpha = p.sliding ? 0.45 : 0.38 - jumpRatio * 0.24;

  ctx.save();
  ctx.translate(p.x, p.baseY + 24);
  ctx.scale(shadowScaleX, shadowScaleY);
  ctx.fillStyle = "rgba(0, 0, 0, " + Math.max(0.08, shadowAlpha) + ")";
  ctx.beginPath();
  ctx.ellipse(0, 0, 22, 8, 0, 0, Math.PI * 2);
  ctx.fill();

  if (p.jumping && jumpRatio < 0.7) {
    ctx.strokeStyle = "rgba(255, 255, 255, " + (0.6 - jumpRatio * 0.7) + ")";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(0, 0, 14 + jumpRatio * 24, 5 + jumpRatio * 9, 0, 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.restore();

  ctx.save();
  ctx.translate(p.x, p.y);

  if (p.jumping) {
    const pulse = 1.08 + jumpRatio * 0.14;
    ctx.scale(pulse, pulse);

    ctx.strokeStyle = SKIN.body;
    ctx.lineWidth = 6;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(-17, -10);
    ctx.lineTo(-26, -24);
    ctx.moveTo(17, -10);
    ctx.lineTo(26, -24);
    ctx.stroke();

    drawPlayerSkin(-24);
  } else if (p.sliding) {
    ctx.scale(1.36, 0.56);

    ctx.fillStyle = SKIN.body;
    ctx.fillRect(-22, -6, 44, 24);

    ctx.fillStyle = SKIN.style === "Ninja" ? "#1e293b" : "#fde68a";
    ctx.beginPath();
    ctx.arc(16, 2, 11, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "rgba(255,255,255,0.65)";
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(0, 6, 26, Math.PI * 0.15, Math.PI * 0.85);
    ctx.stroke();
  } else {
    const bob = Math.sin(p.runPhase) * 2.5;
    ctx.save();
    ctx.translate(0, bob);
    drawPlayerSkin(-24);
    ctx.restore();
  }

  ctx.restore();

  if (state.paused && !state.gameOver) {
    ctx.fillStyle = "rgba(15, 23, 42, 0.65)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#fde047";
    const barW = 14;
    const barH = 48;
    const centerY = canvas.height / 2 - barH / 2;
    ctx.fillRect(canvas.width / 2 - 22, centerY, barW, barH);
    ctx.fillRect(canvas.width / 2 + 8, centerY, barW, barH);
    ctx.font = "bold 14px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("Toque na tela para retomar", canvas.width / 2, centerY + barH + 28);
  }
}

function loop(now) {
  const deltaMs = now - lastFrameTime;
  lastFrameTime = now;
  update(now, deltaMs);
  draw();
  requestAnimationFrame(loop);
}

resetGame(true);
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

game_html = game_html.replace("__BG_COLOR__", config_tema["bg"]).replace("__CONFIG_JSON__", payload_json)

components.html(game_html, height=660)
