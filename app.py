import json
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
    index=1,
)

tema = st.sidebar.selectbox(
    "Tema Visual",
    ["Metrô Clássico", "Cyberpunk Neon", "Deserto Dourado"],
    index=0,
)

# Mapeamento de parâmetros via Python (obstáculos mais espaçados)
config_dificuldade = {
    "Fácil": {"velocidade_base": 3.5, "aceleracao": 0.0008, "max_speed": 10.5, "spawn_ms": 2300},
    "Normal": {"velocidade_base": 4.8, "aceleracao": 0.0014, "max_speed": 13.5, "spawn_ms": 1950},
    "Difícil": {"velocidade_base": 6.5, "aceleracao": 0.0020, "max_speed": 16.0, "spawn_ms": 1600},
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
- **⬅️ / ➡️** ou **A / D**: Trocar de trilho
- **⬆️** ou **W**: Pular (desviar de barreiras baixas)
- **⬇️** ou **S**: Rolar (passar sob barreiras altas)
- **P** ou **Esc**: Pausar / Retomar
- **Espaço**: Reiniciar após colisão
"""
)

# --- TÍTULO ---
st.title("🏃 Subway Python Runner")
st.caption(f"Dificuldade: **{dificuldade}** | Tema: **{tema}**")

payload_json = json.dumps(
    {
        "baseSpeed": config_dificuldade["velocidade_base"],
        "accel": config_dificuldade["aceleracao"],
        "maxSpeed": config_dificuldade["max_speed"],
        "spawnMs": config_dificuldade["spawn_ms"],
        "colors": config_tema,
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
  canvas {
    display: block;
    background: __BG_COLOR__;
    border: 2px solid #334155;
    border-radius: 0 0 10px 10px;
    cursor: pointer;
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
  <canvas id="game" width="420" height="540"></canvas>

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
const pauseBtn = document.getElementById("pause-btn");

const CONFIG = __CONFIG_JSON__;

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
let lastFrameTime = performance.now();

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
  if (!state || state.gameOver) return;
  state.paused = !state.paused;
  updatePauseButton();
}

function resetGame() {
  state = {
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
    actionLabel: "",
    actionTimer: 0,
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
  speedMultEl.textContent = "1.0x";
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
  if (!state.paused && !state.gameOver && state.player.lane > 0) state.player.lane--;
}
function moveRight() {
  if (!state.paused && !state.gameOver && state.player.lane < 2) state.player.lane++;
}
function jump() {
  if (!state.paused && !state.player.jumping && !state.gameOver) {
    state.player.jumping = true;
    state.player.sliding = false;
    state.player.jumpTimer = state.player.jumpDuration;
    state.actionLabel = "PULE ▲";
    state.actionTimer = 24;
    spawnActionParticles("jump");
  }
}
function slide() {
  if (!state.paused && !state.player.sliding && !state.gameOver) {
    state.player.sliding = true;
    state.player.jumping = false;
    state.player.slideTimer = state.player.slideDuration;
    state.actionLabel = "ROLOU ▼";
    state.actionTimer = 24;
    spawnActionParticles("slide");
  }
}

window.addEventListener("keydown", (e) => {
  if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", " "].includes(e.key)) {
    e.preventDefault();
  }
  if (e.key === "p" || e.key === "P" || e.key === "Escape") {
    togglePause();
    return;
  }
  if (state.gameOver && e.key === " ") {
    resetGame();
    return;
  }
  if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") moveLeft();
  if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") moveRight();
  if (e.key === "ArrowUp" || e.key === "w" || e.key === "W") jump();
  if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") slide();
});

canvas.addEventListener("click", () => {
  if (state.gameOver) resetGame();
  else if (state.paused) togglePause();
});

function spawnObstacle() {
  const lane = Math.floor(Math.random() * 3);
  const rand = Math.random();

  let type = "car";
  let w = 64, h = 104;
  let oncomingSpeed = 0;

  if (rand >= 0.60 && rand < 0.80) {
    type = "low_barrier";
    w = 72; h = 26;
  } else if (rand >= 0.80) {
    type = "high_barrier";
    w = 76; h = 34;
  } else {
    if (Math.random() < 0.55) {
      oncomingSpeed = 2.4;
    }
  }

  state.obstacles.push({
    lane,
    type,
    oncomingSpeed,
    x: LANE_CENTERS[lane],
    y: -h - 30,
    w,
    h
  });
}

function spawnCoinLine() {
  const lane = Math.floor(Math.random() * 3);
  for (let i = 0; i < 4; i++) {
    state.coinItems.push({
      lane,
      x: LANE_CENTERS[lane],
      y: -30 - i * 44,
      r: 11
    });
  }
}

function update(now, deltaMs) {
  if (state.gameOver || state.paused) {
    // Compensa o tempo pausado para não disparar spawn instantâneo ao retomar
    state.lastSpawn += deltaMs;
    state.lastCoinSpawn += deltaMs;
    return;
  }

  if (state.speed < CONFIG.maxSpeed) {
    state.speed = Math.min(CONFIG.maxSpeed, state.speed + CONFIG.accel);
  }

  state.score += state.speed * 0.08;
  state.trackOffset = (state.trackOffset + state.speed) % 60;

  if (state.actionTimer > 0) state.actionTimer--;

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

  const spawnInterval = Math.max(920, CONFIG.spawnMs - state.speed * 18);
  if (now - state.lastSpawn > spawnInterval) {
    spawnObstacle();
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
    o.y += state.speed + (o.oncomingSpeed || 0);

    const oLeft = o.x - o.w / 2;
    const oRight = o.x + o.w / 2;
    const oTop = o.y;
    const oBottom = o.y + o.h;

    const hitX = pRight > oLeft && pLeft < oRight;
    const hitY = pBottom > oTop && pTop < oBottom;

    if (hitX && hitY) {
      const dodgedLow = o.type === "low_barrier" && p.jumping;
      const dodgedHigh = o.type === "high_barrier" && p.sliding;
      if (!dodgedLow && !dodgedHigh) {
        state.gameOver = true;
        updatePauseButton();
        const finalScore = Math.floor(state.score);
        if (finalScore > highscore) {
          highscore = finalScore;
          localStorage.setItem("subway_py_highscore", String(highscore));
          highscoreEl.textContent = highscore;
        }
      }
    }

    if (o.y > canvas.height + 50) state.obstacles.splice(i, 1);
  }

  for (let i = state.coinItems.length - 1; i >= 0; i--) {
    const c = state.coinItems[i];
    c.y += state.speed;
    const dist = Math.hypot(c.x - p.x, c.y - p.y);
    if (dist < 32) {
      state.coins++;
      state.score += 10;
      state.coinItems.splice(i, 1);
      continue;
    }
    if (c.y > canvas.height + 30) state.coinItems.splice(i, 1);
  }

  scoreEl.textContent = Math.floor(state.score);
  coinsEl.textContent = state.coins;
  speedMultEl.textContent = (state.speed / CONFIG.baseSpeed).toFixed(1) + "x";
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
    ctx.fillStyle = o.type === "car" ? CONFIG.colors.train : CONFIG.colors.barrier;
    ctx.fillRect(o.x - o.w / 2, o.y, o.w, o.h);

    ctx.fillStyle = "#fff";
    ctx.font = "bold 11px sans-serif";
    ctx.textAlign = "center";
    if (o.type === "car") {
      const isOncoming = (o.oncomingSpeed || 0) > 0;

      ctx.fillStyle = "#0f172a";
      ctx.fillRect(o.x - o.w / 2 + 8, o.y + 16, o.w - 16, 18);
      ctx.fillStyle = "rgba(255,255,255,0.16)";
      ctx.fillRect(o.x - o.w / 2 + 10, o.y + 38, o.w - 20, 38);

      ctx.fillStyle = isOncoming ? "#fef08a" : "#fde047";
      ctx.fillRect(o.x - o.w / 2 + 8, o.y + o.h - 12, 14, 7);
      ctx.fillRect(o.x + o.w / 2 - 22, o.y + o.h - 12, 14, 7);

      if (isOncoming) {
        ctx.strokeStyle = "#fef08a";
        ctx.lineWidth = 2.5;
        ctx.strokeRect(o.x - o.w / 2, o.y, o.w, o.h);

        ctx.fillStyle = "#fef08a";
        ctx.font = "bold 11px sans-serif";
        ctx.fillText("FRENTE ▼", o.x, o.y + 58);
      }
    } else if (o.type === "low_barrier") {
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 2;
      ctx.strokeRect(o.x - o.w / 2, o.y, o.w, o.h);
      ctx.fillStyle = "#0f172a";
      ctx.fillText("PULE ▲", o.x, o.y + 17);
    } else {
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 2;
      ctx.strokeRect(o.x - o.w / 2, o.y, o.w, o.h);
      ctx.fillStyle = "#0f172a";
      ctx.fillText("ROLE ▼", o.x, o.y + 21);
      ctx.fillStyle = "rgba(255,255,255,0.22)";
      ctx.fillRect(o.x - o.w / 2 + 4, o.y + o.h, 4, 24);
      ctx.fillRect(o.x + o.w / 2 - 8, o.y + o.h, 4, 24);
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

    ctx.fillStyle = CONFIG.colors.player;
    ctx.fillRect(-17, -16, 34, 34);

    ctx.strokeStyle = CONFIG.colors.player;
    ctx.lineWidth = 6;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(-17, -10);
    ctx.lineTo(-26, -24);
    ctx.moveTo(17, -10);
    ctx.lineTo(26, -24);
    ctx.stroke();

    ctx.fillStyle = "#fde68a";
    ctx.beginPath();
    ctx.arc(0, -24, 12, 0, Math.PI * 2);
    ctx.fill();
  } else if (p.sliding) {
    ctx.scale(1.36, 0.56);

    ctx.fillStyle = CONFIG.colors.player;
    ctx.fillRect(-22, -6, 44, 24);

    ctx.fillStyle = "#fde68a";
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
    ctx.fillStyle = CONFIG.colors.player;
    ctx.fillRect(-18, -18 + bob, 36, 38);

    ctx.fillStyle = "#fde68a";
    ctx.beginPath();
    ctx.arc(0, -24 + bob, 12, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.restore();

  if (state.actionTimer > 0 && state.actionLabel) {
    ctx.save();
    ctx.globalAlpha = Math.min(1, state.actionTimer / 14);
    ctx.fillStyle = "#0f172a";
    ctx.strokeStyle = "#f8fafc";
    ctx.lineWidth = 1.5;
    const badgeY = p.y - 52;
    ctx.beginPath();
    ctx.roundRect(p.x - 36, badgeY - 12, 72, 20, 8);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#fde047";
    ctx.font = "bold 11px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(state.actionLabel, p.x, badgeY + 2);
    ctx.restore();
  }

  if (state.paused && !state.gameOver) {
    ctx.fillStyle = "rgba(15, 23, 42, 0.72)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#fde047";
    ctx.textAlign = "center";
    ctx.font = "bold 32px sans-serif";
    ctx.fillText("JOGO PAUSADO", canvas.width / 2, canvas.height / 2 - 12);
    ctx.fillStyle = "#e2e8f0";
    ctx.font = "14px sans-serif";
    ctx.fillText("Clique em Retomar, na tela ou aperte P", canvas.width / 2, canvas.height / 2 + 22);
  }

  if (state.gameOver) {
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
  }
}

function loop(now) {
  const deltaMs = now - lastFrameTime;
  lastFrameTime = now;
  update(now, deltaMs);
  draw();
  requestAnimationFrame(loop);
}

resetGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

game_html = game_html.replace("__BG_COLOR__", config_tema["bg"]).replace("__CONFIG_JSON__", payload_json)

components.html(game_html, height=660)
