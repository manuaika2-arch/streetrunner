import streamlit as st
import streamlit.components.v1 as components

# Configuração da página
st.set_page_config(
    page_title="Subway Python Runner",
    page_icon="🏃",
    layout="centered",
)

# --- SIDEBAR (Controles em Python) ---
st.sidebar.title("⚙️ Configurações do Jogo")

dificuldade = st.sidebar.selectbox(
    "Dificuldade",
    ["Fácil", "Normal", "Difícil"],
    index=1
)

tema = st.sidebar.selectbox(
    "Tema Visual",
    ["Metrô Clássico", "Cyberpunk Neon", "Deserto Dourado"],
    index=0
)

# Mapeamento de parâmetros via Python (início mais suave + aceleração gradual + teto)
config_dificuldade = {
    "Fácil":   {"velocidade_base": 3.5, "aceleracao": 0.0008, "max_speed": 10.5, "spawn_ms": 1500},
    "Normal":  {"velocidade_base": 4.8, "aceleracao": 0.0014, "max_speed": 13.5, "spawn_ms": 1250},
    "Difícil": {"velocidade_base": 6.5, "aceleracao": 0.0020, "max_speed": 16.0, "spawn_ms": 1000},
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
st.sidebar.markdown("""
### 🎮 Controles
- **⬅️ / ➡️** ou **A / D**: Trocar de trilho
- **⬆️** ou **W**: Pular (desviar de barreiras baixas)
- **⬇️** ou **S**: Rolar (passar sob barreiras altas)
- **Espaço**: Reiniciar após colisão
""")

# --- TÍTULO ---
st.title("🏃 Subway Python Runner")
st.caption(f"Dificuldade: **{dificuldade}** | Tema: **{tema}**")

# --- ENGINE DO JOGO (HTML5 Canvas + JS injetado pelo Streamlit) ---
game_html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', sans-serif; }}
  body {{
    display: flex;
    flex-direction: column;
    align-items: center;
    background: transparent;
    color: #fff;
    user-select: none;
  }}
  #hud {{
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
  }}
  canvas {{
    display: block;
    background: {config_tema['bg']};
    border: 2px solid #334155;
    border-radius: 0 0 10px 10px;
    cursor: pointer;
  }}
  .controls-row {{
    margin-top: 10px;
    display: flex;
    gap: 8px;
  }}
  .btn {{
    background: #1e293b;
    color: #fff;
    border: 1px solid #475569;
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: bold;
    cursor: pointer;
  }}
  .btn:hover {{ background: #334155; }}
</style>
</head>
<body>
  <div id="hud">
    <span>🏆 <span id="score">0</span></span>
    <span>🪙 <span id="coins">0</span></span>
    <span>⚡ <span id="speed-mult">1.0x</span></span>
    <span>🥇 <span id="highscore">0</span></span>
  </div>
  <canvas id="game" width="420" height="540"></canvas>

  <div class="controls-row">
    <button class="btn" onclick="moveLeft()">⬅️</button>
    <button class="btn" onclick="jump()">⬆️ Pular</button>
    <button class="btn" onclick="slide()">⬇️ Rolar</button>
    <button class="btn" onclick="moveRight()">➡️</button>
  </div>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

const scoreEl = document.getElementById("score");
const coinsEl = document.getElementById("coins");
const speedMultEl = document.getElementById("speed-mult");
const highscoreEl = document.getElementById("highscore");

const CONFIG = {{
  baseSpeed: {config_dificuldade['velocidade_base']},
  accel: {config_dificuldade['aceleracao']},
  maxSpeed: {config_dificuldade['max_speed']},
  spawnMs: {config_dificuldade['spawn_ms']},
  colors: {{
    bg: "{config_tema['bg']}",
    track: "{config_tema['track']}",
    rail: "{config_tema['rail']}",
    player: "{config_tema['player']}",
    train: "{config_tema['train']}",
    barrier: "{config_tema['barrier']}",
    coin: "{config_tema['coin']}",
  }}
}};

const LANE_WIDTH = 100;
const TRACK_LEFT = (canvas.width - LANE_WIDTH * 3) / 2;
const LANE_CENTERS = [
  TRACK_LEFT + LANE_WIDTH * 0.5,
  TRACK_LEFT + LANE_WIDTH * 1.5,
  TRACK_LEFT + LANE_WIDTH * 2.5
];

let highscore = Number(localStorage.getItem("subway_py_highscore") || 0);
highscoreEl.textContent = highscore;

let state;

function resetGame() {{
  state = {{
    running: true,
    gameOver: false,
    speed: CONFIG.baseSpeed,
    score: 0,
    coins: 0,
    trackOffset: 0,
    lastSpawn: performance.now(),
    lastCoinSpawn: performance.now(),
    obstacles: [],
    coinItems: [],
    player: {{
      lane: 1,
      x: LANE_CENTERS[1],
      y: canvas.height - 95,
      width: 44,
      height: 54,
      jumping: false,
      jumpTimer: 0,
      sliding: false,
      slideTimer: 0
    }}
  }};
  speedMultEl.textContent = "1.0x";
}}

function moveLeft() {{
  if (state.player.lane > 0) state.player.lane--;
}}
function moveRight() {{
  if (state.player.lane < 2) state.player.lane++;
}}
function jump() {{
  if (!state.player.jumping && !state.gameOver) {{
    state.player.jumping = true;
    state.player.sliding = false;
    state.player.jumpTimer = 34;
  }}
}}
function slide() {{
  if (!state.player.sliding && !state.gameOver) {{
    state.player.sliding = true;
    state.player.jumping = false;
    state.player.slideTimer = 34;
  }}
}}

window.addEventListener("keydown", (e) => {{
  if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", " "].includes(e.key)) {{
    e.preventDefault();
  }}
  if (state.gameOver && e.key === " ") {{
    resetGame();
    return;
  }}
  if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") moveLeft();
  if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") moveRight();
  if (e.key === "ArrowUp" || e.key === "w" || e.key === "W") jump();
  if (e.key === "ArrowDown" ||
