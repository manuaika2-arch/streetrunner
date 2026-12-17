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
  if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") slide();
}});

canvas.addEventListener("click", () => {{
  if (state.gameOver) resetGame();
}});

function spawnObstacle() {{
  const lane = Math.floor(Math.random() * 3);
  const rand = Math.random();
  let type = "train"; // não pode pular nem rolar
  let w = 68, h = 115;

  if (rand < 0.35) {{
    type = "low_barrier"; // pular
    w = 70; h = 30;
  }} else if (rand < 0.65) {{
    type = "high_barrier"; // rolar
    w = 74; h = 36;
  }}

  state.obstacles.push({{
    lane,
    type,
    x: LANE_CENTERS[lane],
    y: -h - 20,
    w,
    h
  }});
}}

function spawnCoinLine() {{
  const lane = Math.floor(Math.random() * 3);
  for (let i = 0; i < 4; i++) {{
    state.coinItems.push({{
      lane,
      x: LANE_CENTERS[lane],
      y: -30 - i * 44,
      r: 11
    }});
  }}
}}

function update(now) {{
  if (state.gameOver) return;

  // Aceleração gradual com limite máximo
  if (state.speed < CONFIG.maxSpeed) {{
    state.speed = Math.min(CONFIG.maxSpeed, state.speed + CONFIG.accel);
  }}

  state.score += state.speed * 0.08;
  state.trackOffset = (state.trackOffset + state.speed) % 60;

  // Movimento suave entre trilhos
  const targetX = LANE_CENTERS[state.player.lane];
  state.player.x += (targetX - state.player.x) * 0.25;

  if (state.player.jumping) {{
    state.player.jumpTimer--;
    if (state.player.jumpTimer <= 0) state.player.jumping = false;
  }}
  if (state.player.sliding) {{
    state.player.slideTimer--;
    if (state.player.slideTimer <= 0) state.player.sliding = false;
  }}

  // Spawn de obstáculos e moedas
  if (now - state.lastSpawn > Math.max(450, CONFIG.spawnMs - state.speed * 35)) {{
    spawnObstacle();
    state.lastSpawn = now;
  }}
  if (now - state.lastCoinSpawn > 1800) {{
    spawnCoinLine();
    state.lastCoinSpawn = now;
  }}

  // Atualizar obstáculos e colisão
  const p = state.player;
  const pLeft = p.x - p.width / 2 + 6;
  const pRight = p.x + p.width / 2 - 6;
  const pTop = p.y - p.height / 2 + 6;
  const pBottom = p.y + p.height / 2 - 6;

  for (let i = state.obstacles.length - 1; i >= 0; i--) {{
    const o = state.obstacles[i];
    o.y += state.speed;

    const oLeft = o.x - o.w / 2;
    const oRight = o.x + o.w / 2;
    const oTop = o.y;
    const oBottom = o.y + o.h;

    const hitX = pRight > oLeft && pLeft < oRight;
    const hitY = pBottom > oTop && pTop < oBottom;

    if (hitX && hitY) {{
      const dodgedLow = o.type === "low_barrier" && p.jumping;
      const dodgedHigh = o.type === "high_barrier" && p.sliding;
      if (!dodgedLow && !dodgedHigh) {{
        state.gameOver = true;
        const finalScore = Math.floor(state.score);
        if (finalScore > highscore) {{
          highscore = finalScore;
          localStorage.setItem("subway_py_highscore", String(highscore));
          highscoreEl.textContent = highscore;
        }}
      }}
    }}

    if (o.y > canvas.height + 50) state.obstacles.splice(i, 1);
  }}

  // Atualizar moedas
  for (let i = state.coinItems.length - 1; i >= 0; i--) {{
    const c = state.coinItems[i];
    c.y += state.speed;
    const dist = Math.hypot(c.x - p.x, c.y - p.y);
    if (dist < 32) {{
      state.coins++;
      state.score += 10;
      state.coinItems.splice(i, 1);
      continue;
    }}
    if (c.y > canvas.height + 30) state.coinItems.splice(i, 1);
  }}

  scoreEl.textContent = Math.floor(state.score);
  coinsEl.textContent = state.coins;
  speedMultEl.textContent = (state.speed / CONFIG.baseSpeed).toFixed(1) + "x";
}}

function draw() {{
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Fundo e trilhos
  ctx.fillStyle = CONFIG.colors.track;
  ctx.fillRect(TRACK_LEFT, 0, LANE_WIDTH * 3, canvas.height);

  // Linhas divisórias
  ctx.strokeStyle = CONFIG.colors.rail;
  ctx.lineWidth = 3;
  for (let i = 0; i <= 3; i++) {{
    const x = TRACK_LEFT + i * LANE_WIDTH;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, canvas.height);
    ctx.stroke();
  }}

  // Dormentes (efeito de movimento)
  ctx.fillStyle = "rgba(255,255,255,0.12)";
  for (let y = state.trackOffset - 60; y < canvas.height; y += 60) {{
    ctx.fillRect(TRACK_LEFT + 10, y, LANE_WIDTH * 3 - 20, 8);
  }}

  // Moedas
  for (const c of state.coinItems) {{
    ctx.beginPath();
    ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2);
    ctx.fillStyle = CONFIG.colors.coin;
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#b45309";
    ctx.stroke();
  }}

  // Obstáculos
  for (const o of state.obstacles) {{
    ctx.fillStyle = o.type === "train" ? CONFIG.colors.train : CONFIG.colors.barrier;
    ctx.fillRect(o.x - o.w / 2, o.y, o.w, o.h);

    ctx.fillStyle = "#fff";
    ctx.font = "bold 11px sans-serif";
    ctx.textAlign = "center";
    if (o.type === "train") {{
      ctx.fillStyle = "#1e293b";
      ctx.fillRect(o.x - o.w / 2 + 8, o.y + 10, o.w - 16, 22);
      ctx.fillStyle = "#fde047";
      ctx.fillRect(o.x - o.w / 2 + 10, o.y + o.h - 14, 14, 8);
      ctx.fillRect(o.x + o.w / 2 - 24, o.y + o.h - 14, 14, 8);
    }} else if (o.type === "low_barrier") {{
      ctx.fillText("PULE ▲", o.x, o.y + 19);
    }} else {{
      ctx.fillText("ROLE ▼", o.x, o.y + 22);
    }}
  }}

  // Jogador
  const p = state.player;
  const scale = p.jumping ? 1.25 : p.sliding ? 0.72 : 1;
  ctx.save();
  ctx.translate(p.x, p.y);
  ctx.scale(scale, scale);

  // Sombra
  ctx.fillStyle = "rgba(0,0,0,0.35)";
  ctx.beginPath();
  ctx.ellipse(0, 24, 20, 8, 0, 0, Math.PI * 2);
  ctx.fill();

  // Corpo
  ctx.fillStyle = CONFIG.colors.player;
  ctx.fillRect(-18, -18, 36, 38);
  // Cabeça
  ctx.fillStyle = "#fde68a";
  ctx.beginPath();
  ctx.arc(0, -24, 12, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Tela de Game Over
  if (state.gameOver) {{
    ctx.fillStyle = "rgba(15, 23, 42, 0.78)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#fff";
    ctx.textAlign = "center";
    ctx.font = "bold 34px sans-serif";
    ctx.fillText("GAME OVER", canvas.width / 2, canvas.height / 2 - 20);
    ctx.font = "18px sans-serif";
    ctx.fillText("Pontuação: " + Math.floor(state.score), canvas.width / 2, canvas.height / 2 + 18);
    ctx.font = "14px sans-serif";
    ctx.fillStyle = "#94a3b8";
    ctx.fillText("Clique na tela ou aperte ESPAÇO", canvas.width / 2, canvas.height / 2 + 52);
  }}
}}

function loop(now) {{
  update(now);
  draw();
  requestAnimationFrame(loop);
}}

resetGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(game_html, height=660)
