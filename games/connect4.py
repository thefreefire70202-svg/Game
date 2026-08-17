import json
import random
import string
from fastapi import WebSocket, WebSocketDisconnect

GAME_NAME = "Connect 4"
GAME_TYPE = "multiplayer"
GAME_LOGO = "🔴🟡"

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LucidXO - Connect 4</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#030914;--red:#ff4d6d;--yellow:#ffea00;--text:#eaf5ff;}
body{min-height:100vh;display:flex;justify-content:center;align-items:center;padding:18px;color:var(--text);font-family:Inter,sans-serif;background:radial-gradient(circle at 18% 15%,rgba(255,50,100,.15),transparent 32%),radial-gradient(circle at 85% 85%,rgba(255,200,0,.15),transparent 34%),var(--bg);}
.app{width:min(560px,100%);min-height:760px;padding:24px;border:1px solid rgba(255,100,100,.2);border-radius:34px;background:linear-gradient(135deg,rgba(50,20,30,.3),rgba(20,10,15,.5));backdrop-filter:blur(24px); display:flex; flex-direction:column;}
.status{width:100%;height:60px;display:flex;align-items:center;justify-content:center;border-radius:20px;background:rgba(255,255,255,.05);font-size:22px;font-weight:650;margin-bottom:20px;}
.board{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;background:rgba(20,40,80,.6);padding:12px;border-radius:24px;border:2px solid rgba(100,150,255,.3); box-shadow: 0 10px 30px rgba(0,0,0,0.5);}
.cell{aspect-ratio:1;border-radius:50%;background:rgba(5,10,20,.8);cursor:pointer;display:flex;align-items:center;justify-content:center;box-shadow:inset 0 4px 8px rgba(0,0,0,0.5);}
.cell:hover{background:rgba(255,255,255,.1);}
.chip{width:90%;height:90%;border-radius:50%;animation: dropIn 0.4s cubic-bezier(0.25, 1, 0.5, 1) forwards;}
@keyframes dropIn {0%{transform:translateY(-200px);opacity:0;}100%{transform:translateY(0);opacity:1;}}
.red{background:radial-gradient(circle at 30% 30%, #ff8fa3, var(--red)); box-shadow: 0 0 15px rgba(255,77,109,0.5);}
.yellow{background:radial-gradient(circle at 30% 30%, #fff380, var(--yellow)); box-shadow: 0 0 15px rgba(255,234,0,0.5);}
.cell.win .chip{box-shadow: 0 0 30px #fff; border: 3px solid #fff;}
#gamePage { display: none; flex:1;} section{flex:1;}
.room-card{padding:24px;margin:10px auto;border-radius:28px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);}
input, .btn{width:100%;height:54px;border-radius:16px;font-size:16px;margin-top:10px;}
input{background:rgba(0,0,0,.5);color:white;text-align:center;border:1px solid rgba(255,255,255,.2);}
.btn{background:linear-gradient(135deg,var(--red),#b00020);color:white;border:none;font-weight:bold;cursor:pointer;}
.btn:disabled{opacity:0.5;}
.players{display:flex;justify-content:space-between;margin-bottom:20px;}
.player{text-align:center;padding:10px;border-radius:15px;background:rgba(255,255,255,.05);flex:1;margin:0 5px;}
.back{display:block;text-align:center;margin-top:20px;color:#ccc;text-decoration:none;}
</style>
</head>
<body>
<main class="app">
  <section id="roomPage">
    <h1 style="text-align:center;margin-bottom:20px;">Connect 4</h1>
    <div class="room-card">
      <h2>Create Room</h2>
      <button id="createBtn" class="btn" onclick="createRoom()">Create Room</button>
      <div id="createdRoom" style="text-align:center; margin-top:10px; font-size:24px; letter-spacing:5px;"></div>
    </div>
    <div class="room-card">
      <h2>Join Room</h2>
      <input id="roomInput" maxlength="4" placeholder="4-Letter Code">
      <button id="joinBtn" class="btn" style="background:var(--yellow);color:black;" onclick="joinRoom()">Join</button>
    </div>
    <a href="/" class="back">← Back to Arcade</a>
  </section>

  <section id="gamePage">
    <div class="status" id="gameStatus">Waiting...</div>
    <div class="players">
      <div class="player">You: <span id="myColor"></span></div>
      <div class="player">Room: <span id="roomDisplay"></span></div>
    </div>
    <div class="board" id="board"></div>
    <button id="restartBtn" class="btn" style="display:none;margin-top:20px;" onclick="ws.send(JSON.stringify({action:'restart'}))">Play Again</button>
    <a href="/connect4" class="back">← Leave Room</a>
  </section>

  <!-- VISIBLE BANNER AD -->
  <div style="margin-top: 25px; text-align: center; width: 100%; display: flex; justify-content: center; overflow: hidden;">
      <script async="async" data-cfasync="false" src="https://pl30883922.effectivecpmnetwork.com/785233c8a66c1be0a3944ecc0e606963/invoke.js"></script>
      <div id="container-785233c8a66c1be0a3944ecc0e606963"></div>
  </div>
</main>

<!-- BACKGROUND POPUNDER AD -->
<script src="https://pl30883923.effectivecpmnetwork.com/38/b9/7c/38b97c2c3cb3e56a40c90059b676e3c0.js"></script>

<script>
const ws = new WebSocket(`${window.location.protocol==="https:"?"wss:":"ws:"}//${window.location.host}/ws/connect4`);
setInterval(() => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ action: "ping" })); }, 30000); 

let mySymbol = "", currentTurn = "", isGameActive = false, cells = [];
const boardEl = document.getElementById("board");

function initBoard() {
  boardEl.innerHTML = ""; cells = [];
  for(let i = 0; i < 42; i++) {
    const cell = document.createElement("div"); cell.className = "cell";
    cell.onclick = () => { if (isGameActive && currentTurn === mySymbol) ws.send(JSON.stringify({ action: "move", col: i % 7 })); };
    boardEl.appendChild(cell); cells.push(cell);
  }
}
initBoard();

function createRoom(){ document.getElementById("createBtn").disabled=true; ws.send(JSON.stringify({ action: "create" })); }
function joinRoom(){ document.getElementById("joinBtn").disabled=true; ws.send(JSON.stringify({ action: "join", room: document.getElementById("roomInput").value.trim().toUpperCase() })); }

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === "room_created") {
    document.getElementById("createdRoom").textContent = data.room; mySymbol = data.symbol;
  } else if (data.type === "start") {
    mySymbol = data.symbol; currentTurn = data.turn; isGameActive = true;
    document.getElementById("roomDisplay").textContent = data.room;
    document.getElementById("myColor").textContent = mySymbol === "R" ? "🔴 Red" : "🟡 Yellow";
    document.getElementById("roomPage").style.display="none"; document.getElementById("gamePage").style.display="block";
    updateStatus(); initBoard();
  } else if (data.type === "update") {
    currentTurn = data.turn;
    data.board.forEach((val, i) => {
      if (val && !cells[i].hasChildNodes()) {
        const chip = document.createElement("div"); chip.className = "chip " + (val==="R"?"red":"yellow");
        cells[i].appendChild(chip);
      }
    });
    if (data.winner) {
      isGameActive = false;
      document.getElementById("gameStatus").textContent = data.winner === "Draw" ? "Draw!" : (data.winner === mySymbol ? "You Won!" : "You Lost!");
      data.combo.forEach(idx => cells[idx].classList.add("win"));
      document.getElementById("restartBtn").style.display="block";
    } else updateStatus();
  } else if (data.type === "restart") {
    isGameActive = true; initBoard(); document.getElementById("restartBtn").style.display="none"; updateStatus();
  } else if (data.type === "opponent_left") { alert("Opponent left"); location.reload(); }
};
function updateStatus() { document.getElementById("gameStatus").textContent = currentTurn === mySymbol ? "Your Turn" : "Opponent's Turn"; }
</script>
</body>
</html>
"""

rooms = {}

def check_win(board):
    for r in range(6):
        for c in range(4):
            i = r*7 + c
            if board[i] and board[i] == board[i+1] == board[i+2] == board[i+3]: return board[i], [i, i+1, i+2, i+3]
    for r in range(3):
        for c in range(7):
            i = r*7 + c
            if board[i] and board[i] == board[i+7] == board[i+14] == board[i+21]: return board[i], [i, i+7, i+14, i+21]
    for r in range(3):
        for c in range(4):
            i = r*7 + c
            if board[i] and board[i] == board[i+8] == board[i+16] == board[i+24]: return board[i], [i, i+8, i+16, i+24]
    for r in range(3):
        for c in range(3, 7):
            i = r*7 + c
            if board[i] and board[i] == board[i+6] == board[i+12] == board[i+18]: return board[i], [i, i+6, i+12, i+18]
    if None not in board: return "Draw", []
    return None, []

def get_drop_cell(board, col):
    for r in range(5, -1, -1):
        if board[r*7 + col] is None: return r*7 + col
    return None

async def handle_websocket(websocket: WebSocket):
    await websocket.accept()
    current_room = None
    player_symbol = None

    try:
        while True:
            req = await websocket.receive_json()
            action = req.get("action")
            if action == "ping": continue

            if action == "create":
                if current_room: continue
                code = ''.join(random.choices(string.ascii_uppercase, k=4))
                current_room = code
                player_symbol = "R" 
                rooms[code] = {"players": [{"ws": websocket, "symbol": "R"}], "board": [None] * 42, "turn": "R", "game_active": False}
                await websocket.send_json({"type": "room_created", "room": code, "symbol": "R"})

            elif action == "join":
                if current_room: continue
                code = req.get("room", "").upper()
                if code in rooms and len(rooms[code]["players"]) == 1:
                    current_room = code
                    player_symbol = "Y" 
                    rooms[code]["players"].append({"ws": websocket, "symbol": "Y"})
                    rooms[code]["game_active"] = True
                    await rooms[code]["players"][0]["ws"].send_json({"type": "start", "turn": "R", "symbol": "R", "room": code})
                    await websocket.send_json({"type": "start", "turn": "R", "symbol": "Y", "room": code})

            elif action == "move":
                if not current_room or not rooms.get(current_room, {}).get("game_active"): continue
                room = rooms[current_room]
                col = req.get("col")
                if isinstance(col, int) and 0 <= col <= 6 and room["turn"] == player_symbol:
                    target_cell = get_drop_cell(room["board"], col)
                    if target_cell is not None:
                        room["board"][target_cell] = player_symbol
                        winner, combo = check_win(room["board"])
                        if winner: room["game_active"] = False
                        next_turn = "Y" if player_symbol == "R" else "R"
                        room["turn"] = next_turn
                        for p in room["players"]:
                            await p["ws"].send_json({"type": "update", "board": room["board"], "turn": next_turn, "winner": winner, "combo": combo})

            elif action == "restart":
                if current_room in rooms and not rooms[current_room]["game_active"]:
                    rooms[current_room]["board"] = [None] * 42
                    rooms[current_room]["turn"] = "R"
                    rooms[current_room]["game_active"] = True
                    for p in rooms[current_room]["players"]:
                        await p["ws"].send_json({"type": "restart", "board": rooms[current_room]["board"], "turn": "R"})

    except WebSocketDisconnect: pass
    finally:
        if current_room and current_room in rooms:
            for p in rooms[current_room]["players"]:
                if p["ws"] != websocket:
                    try: await p["ws"].send_json({"type": "opponent_left"})
                    except: pass
            del rooms[current_room]
