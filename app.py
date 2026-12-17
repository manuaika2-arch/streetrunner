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

# Mapeamento de parâmetros via Python (início mais suave + aceleração gradual + teto)
config_dificuldade = {
    "Fácil": {"velocidade_base": 3.5, "aceleracao": 0.0008, "max_speed": 10.5, "spawn_ms": 1500},
    "Normal": {"velocidade_base": 4.8, "aceleracao": 0.0014, "max_speed": 13.5, "spawn_ms": 1250},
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
st.sidebar.markdown(
    """
### 🎮 Controles
- **⬅️ / ➡️** ou **A / D**: Trocar de trilho
- **⬆️** ou **W**: Pular (desviar de barreiras baixas)
- **⬇️** ou **S**: Rolar (passar sob barreiras altas)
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
    gap: 8px;
  }
  .btn {
    background: #1e293b;
    color: #fff;
    border: 1px solid #475569;
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: bold;
    cursor: pointer;
  }
  .btn:hover { background: #334155; }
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
    <button class="btn" onclick="moveRight
