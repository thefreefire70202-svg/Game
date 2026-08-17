import json
import random
import string
from fastapi import WebSocket, WebSocketDisconnect

GAME_NAME = "Tic Tac Toe"
GAME_TYPE = "multiplayer"
GAME_LOGO = "❌⭕"

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LucidXO - Tic Tac Toe</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#030914;--blue:#42aaff;--purple:#c36cff;--text:#eaf5ff;--line:rgba(130,190,255,.34);}
body{min-height:100vh;display:flex;justify-content:center;align-items:center;padding:18px;color:var(--text);font-family:Inter,sans-serif;background:radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%),var(--bg);}
.app{width:min(520px,100%);min-height:760px;position:relative;overflow:hidden;padding:34px 28px 40px;border:1px solid rgba(180,220,255,.35);border-radius:34px;background:linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48));box-shadow:inset 0 0 35px rgba(100,170,255,.08),0 0 55px rgba(50,120,255,.12);backdrop-filter:blur(24px); display:flex; flex-direction:column;}
.top-space{height:125px}
.status{width:min(390px,90%);margin:0 auto 20px;height:66px;display:flex;align-items:center;justify-content:center;border:1px solid rgba(130,190,255,.42);border-radius:34px;background:rgba(20,39,73,.38);box-shadow:inset 0 0 18px rgba(70,150,255,.12);font-size:22px;font-weight:650;}
.players{display:flex;justify-content:space-between;align-items:center;margin-bottom:26px;}
.player{width:128px;min-height:170px;padding:18px 10px;text-align:center;border-radius:26px;background:rgba(20,38,67,.42);border:1px solid var(--line);box-shadow:inset 0 0 18px rgba(90,160,255,.10);}
.player.opponent{border-color:rgba(205,120,255,.38)}
.symbol{font-size:68px;line-height:.9;font-weight:300;text-shadow:0 0 14px currentColor;animation: popIn 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;}
@keyframes popIn {0% { transform: scale(0.3); opacity: 0; } 100% { transform: scale(1); opacity: 1; }}
.x{color:#57b6ff} .o{color:#ce78ff}
.player-name{margin-top:12px;font-size:17px} .score{font-size:26px;margin-top:7px}
.progress{width:45px;height:4px;border-radius:10px;margin:12px auto 0;background:var(--blue);box-shadow:0 0 9px var(--blue);}
.opponent .progress{background:var(--purple);box-shadow:0 0 9px var(--purple)}
.board{width:min(390px,100%);aspect-ratio:1;margin:0 auto;padding:14px;display:grid;grid-template-columns:repeat(3,1fr);border:1px solid rgba(150,210,255,.48);border-radius:34px;background:rgba(8,23,49,.42);box-shadow:inset 0 0 25px rgba(70,160,255,.10);}
.cell{display:flex;align-items:center;justify-content:center;border-right:1px solid rgba(130,190,255,.38);border-bottom:1px solid rgba(130,190,255,.38);cursor:pointer;}
.cell:nth-child(3n){border-right:0} .cell:nth-child(n+7){border-bottom:0}
.cell.win{background:rgba(76, 175, 80, 0.25); box-shadow: inset 0 0 20px rgba(76, 175, 80, 0.4);}
.cell .symbol{font-size:70px}
#gamePage { display: none; flex:1;} .room-page{ display:block; flex:1;}
.page-title{text-align:center;font-size:34px;font-weight:700;margin:30px 0 8px;}
.page-subtitle{text-align:center;color:#9eb7d6;margin-bottom:34px;}
.room-card{padding:24px;margin:0 auto 18px;width:min(410px,100%);border-radius:28px;background:rgba(15,31,59,.42);border:1px solid rgba(140,200,255,.3);}
.room-card h2{font-size:20px;margin-bottom:9px} .room-card p{color:#9eb7d6;font-size:14px;margin-bottom:18px}
input{width:100%;height:54px;border:1px solid rgba(150,205,255,.3);border-radius:16px;outline:none;color:white;background:rgba(5,17,36,.5);padding:0 16px;font-size:17px;text-align:center;}
.btn{width:100%;height:54px;margin-top:12px;border:1px solid rgba(130,195,255,.42);border-radius:17px;color:white;background:linear-gradient(135deg,rgba(48,145,255,.25),rgba(157,77,255,.22));cursor:pointer;font-size:16px;font-weight:650;}
.btn:disabled{opacity:0.5;pointer-events:none;}
.room-code{text-align:center;font-size:36px;letter-spacing:7px;margin:14px 0;color:#42aaff;}
.back{display:block;text-align:center;margin:28px auto 0;color:#9fcaff;cursor:pointer;text-decoration:none;}
.toast { text-align:center; color: #ffeb3b; font-weight: bold; margin-bottom: 10px; font-size: 18px; text-shadow: 0 0 10px rgba(255,235,59,0.5); }
</style>
</head>
<body>
<main class="app">
  <section id="roomPage" class="room-page">
    <div class="page-title">Tic Tac Toe</div>
    <div class="page-subtitle">Create a room or join a game</div>
    <div class="room-card">
      <h2>Create Room</h2>
      <button id="createBtn" class="btn" onclick="createRoom()">Create New Room</button>
      <div id="createdRoom"></div>
    </div>
    <div class="room-card">
      <h2>Join Room</h2>
      <input id="roomInput" maxlength="4" placeholder="Enter 4-letter code">
      <button id="joinBtn" class="btn" onclick="joinRoom()">Join Game</button>
    </div>
    <a href="/" class="back">← Back to Arcade</a>
  </section>

  <section id="gamePage">
    <div class="top-space" style="height: 20px; margin-bottom: 10px; text-align: center; color: #9eb7d6; font-weight: bold; letter-spacing: 2px;">
      ROOM: <span id="gameRoomCodeDisplay" style="color: #fff;">----</span>
    </div>
    <div id="toastMessage" class="toast"></div>
    <div class="status" id="gameStatus">Waiting...</div>
    <div class="players">
      <div class="player">
        <div class="symbol" id="youSymbolMark">×</div>
        <div class="player-name">You</div>
        <div class="score" id="youScore">0</div>
        <div class="progress"></div>
      </div>
      <div class="player opponent">
        <div class="symbol" id="opponentSymbolMark">○</div>
        <div class="player-name">Opponent</div>
        <div class="score" id="opponentScore">0</div>
        <div class="progress"></div>
      </div>
    </div>
    <div class="board" id="board"></div>
    <button id="restartBtn" class="btn" style="display:none; margin-top:28px;" onclick="restartGame()">Play Again</button>
    <a href="/tictactoe" class="back" id="leaveBtn">← Leave Room</a>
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
const ws = new WebSocket(`${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}/ws/tictactoe`);
setInterval(() => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ action: "ping" })); }, 30000); 

let mySymbol = "", currentTurn = "", isGameActive = false, myWins = 0, opponentWins = 0, cells = [];
const boardEl = document.getElementById("board"), gameStatus = document.getElementById("gameStatus");

function initBoard() {
  boardEl.innerHTML = ""; cells = [];
  for(let i = 0; i < 9; i++) {
    const cell = document.createElement("div"); cell.className = "cell";
    cell.onclick = () => { if (isGameActive && currentTurn === mySymbol && !cell.hasChildNodes()) ws.send(JSON.stringify({ action: "move", cell: i })); };
    boardEl.appendChild(cell); cells.push(cell);
  }
}
initBoard();

function createRoom(){ document.getElementById("createBtn").disabled = true; document.getElementById("joinBtn").disabled = true; ws.send(JSON.stringify({ action: "create" })); }
function joinRoom(){ const c = document.getElementById("roomInput").value.trim().toUpperCase(); if(c){ document.getElementById("joinBtn").disabled = true; document.getElementById("createBtn").disabled = true; ws.send(JSON.stringify({ action: "join", room: c })); } }
function restartGame(){ ws.send(JSON.stringify({ action: "restart" })); }

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === "room_created") {
    document.getElementById("createBtn").style.display = "none";
    document.getElementById("createdRoom").innerHTML = `<div class="room-code">${data.room}</div><p style="text-align:center;color:#ce78ff;">Waiting for opponent...</p>`;
    mySymbol = data.symbol;
  } 
  else if (data.type === "start") {
    mySymbol = data.symbol; currentTurn = data.turn; isGameActive = true;
    document.getElementById("youSymbolMark").textContent = mySymbol==="X"?"×":"○";
    document.getElementById("youSymbolMark").className = `symbol ${mySymbol.toLowerCase()}`;
    document.getElementById("opponentSymbolMark").textContent = mySymbol==="X"?"○":"×";
    document.getElementById("opponentSymbolMark").className = `symbol ${mySymbol==="X"?"o":"x"}`;
    document.getElementById("gameRoomCodeDisplay").textContent = data.room;
    
    const toast = document.getElementById("toastMessage");
    if(data.msg) { toast.textContent = data.msg; setTimeout(() => toast.textContent="", 4000); }
    
    document.getElementById("roomPage").style.display="none"; document.getElementById("gamePage").style.display="block";
    initBoard(); updateStatusText();
  } 
  else if (data.type === "update") {
    currentTurn = data.turn;
    data.board.forEach((val, i) => {
      if (val && !cells[i].hasChildNodes()) {
        const s = document.createElement("div"); s.className = "symbol " + val.toLowerCase(); s.textContent = val==="X"?"×":"○";
        cells[i].appendChild(s);
      }
    });
    if (data.winner) {
      isGameActive = false;
      if (data.winner === "Draw") { gameStatus.textContent = "Draw!"; gameStatus.style.color = "#9eb7d6"; } 
      else {
        if (data.winner === mySymbol) { gameStatus.textContent = "You Won!"; gameStatus.style.color = "#42aaff"; myWins++; document.getElementById("youScore").textContent = myWins; } 
        else { gameStatus.textContent = "You Lost"; gameStatus.style.color = "#c36cff"; opponentWins++; document.getElementById("opponentScore").textContent = opponentWins; }
        data.combo.forEach(idx => cells[idx].classList.add("win"));
      }
      document.getElementById("restartBtn").style.display = "block";
    } else updateStatusText();
  } 
  else if (data.type === "restart") {
    isGameActive = true; currentTurn = data.turn; initBoard(); updateStatusText(); document.getElementById("restartBtn").style.display = "none";
  } 
  else if (data.type === "error") { alert(data.message); document.getElementById("joinBtn").disabled = false; document.getElementById("createBtn").disabled = false; } 
  else if (data.type === "opponent_left") { alert("Opponent left"); location.reload(); }
};
function updateStatusText() {
  gameStatus.textContent = currentTurn === mySymbol ? "Your Turn" : "Opponent's Turn";
  gameStatus.style.color = currentTurn === mySymbol ? "#42aaff" : "#c36cff";
}
</script>
</body>
</html>
"""

rooms = {}

def check_win(board):
    combos = [(0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6)]
    for a, b, c in combos:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], [a, b, c]
    if None not in board: return "Draw", []
    return None, []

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
                player_symbol = "X"
                rooms[code] = {"players": [{"ws": websocket, "symbol": "X"}], "board": [None] * 9, "turn": "X", "game_active": False}
                await websocket.send_json({"type": "room_created", "room": code, "symbol": "X"})

            elif action == "join":
                if current_room: continue
                code = req.get("room", "").upper()
                if code in rooms and len(rooms[code]["players"]) == 1:
                    current_room = code
                    
                    if random.choice([True, False]):
                        player_symbol = "O"
                        rooms[code]["players"].append({"ws": websocket, "symbol": "O"})
                        await rooms[code]["players"][0]["ws"].send_json({"type": "start", "turn": "X", "symbol": "X", "room": code, "msg": "Coin Toss: You go first!"})
                        await websocket.send_json({"type": "start", "turn": "X", "symbol": "O", "room": code, "msg": "Coin Toss: Opponent goes first!"})
                    else:
                        player_symbol = "X"
                        rooms[code]["players"][0]["symbol"] = "O"
                        rooms[code]["players"].append({"ws": websocket, "symbol": "X"})
                        await rooms[code]["players"][0]["ws"].send_json({"type": "start", "turn": "X", "symbol": "O", "room": code, "msg": "Coin Toss: Opponent goes first!"})
                        await websocket.send_json({"type": "start", "turn": "X", "symbol": "X", "room": code, "msg": "Coin Toss: You go first!"})
                    
                    rooms[code]["game_active"] = True
                else:
                    await websocket.send_json({"type": "error", "message": "Room full or invalid."})

            elif action == "move":
                if not current_room or not rooms.get(current_room, {}).get("game_active"): continue
                room = rooms[current_room]
                cell = req.get("cell")
                if isinstance(cell, int) and 0 <= cell <= 8 and room["turn"] == player_symbol and room["board"][cell] is None:
                    room["board"][cell] = player_symbol
                    winner, combo = check_win(room["board"])
                    if winner: room["game_active"] = False
                    next_turn = "O" if player_symbol == "X" else "X"
                    room["turn"] = next_turn
                    for p in room["players"]:
                        await p["ws"].send_json({"type": "update", "board": room["board"], "turn": next_turn, "winner": winner, "combo": combo})

            elif action == "restart":
                if current_room in rooms and not rooms[current_room]["game_active"]:
                    rooms[current_room]["board"] = [None] * 9
                    rooms[current_room]["turn"] = "X"
                    rooms[current_room]["game_active"] = True
                    for p in rooms[current_room]["players"]:
                        await p["ws"].send_json({"type": "restart", "board": rooms[current_room]["board"], "turn": "X"})

    except WebSocketDisconnect: pass
    finally:
        if current_room and current_room in rooms:
            for p in rooms[current_room]["players"]:
                if p["ws"] != websocket:
                    try: await p["ws"].send_json({"type": "opponent_left"})
                    except: pass
            del rooms[current_room]
