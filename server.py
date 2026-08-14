import os
import json
import random
import string
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()

# === HTML/CSS/JS Frontend (Liquid Glass UI + Anti-Spam Logic) ===
HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LucidXO - Liquid Glass</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#030914;
  --glass:rgba(15,30,58,.42);
  --line:rgba(130,190,255,.34);
  --blue:#42aaff;
  --purple:#c36cff;
  --text:#eaf5ff;
}
body{
  min-height:100vh;
  display:flex;
  justify-content:center;
  align-items:center;
  padding:18px;
  color:var(--text);
  font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;
  background:
    radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),
    radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%),
    var(--bg);
}
.app{
  width:min(520px,100%);
  min-height:760px;
  position:relative;
  overflow:hidden;
  padding:34px 28px 40px;
  border:1px solid rgba(180,220,255,.35);
  border-radius:34px;
  background:linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48));
  box-shadow:inset 0 0 35px rgba(100,170,255,.08),0 0 55px rgba(50,120,255,.12);
  backdrop-filter:blur(24px);
}
.app:before{
  content:"";
  position:absolute;
  inset:0;
  pointer-events:none;
  border-radius:inherit;
  box-shadow:inset 2px 2px 10px rgba(255,255,255,.18),inset -2px -2px 12px rgba(160,80,255,.18);
}
.top-space{height:125px}
.status{
  width:min(390px,90%);
  margin:0 auto 42px;
  height:66px;
  display:flex;
  align-items:center;
  justify-content:center;
  border:1px solid rgba(130,190,255,.42);
  border-radius:34px;
  background:rgba(20,39,73,.38);
  box-shadow:inset 0 0 18px rgba(70,150,255,.12),0 0 18px rgba(50,130,255,.12);
  font-size:22px;
  font-weight:650;
  letter-spacing:.2px;
  transition: all 0.3s ease;
}
.players{
  display:flex;
  justify-content:space-between;
  align-items:center;
  margin-bottom:26px;
}
.player{
  width:128px;
  min-height:170px;
  padding:18px 10px;
  text-align:center;
  border-radius:26px;
  background:rgba(20,38,67,.42);
  border:1px solid var(--line);
  box-shadow:inset 0 0 18px rgba(90,160,255,.10);
}
.player.opponent{border-color:rgba(205,120,255,.38)}
.symbol{
  font-size:68px;
  line-height:.9;
  font-weight:300;
  text-shadow:0 0 14px currentColor;
  animation: popIn 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
}
@keyframes popIn {
  0% { transform: scale(0.3); opacity: 0; }
  100% { transform: scale(1); opacity: 1; }
}
.x{color:#57b6ff}
.o{color:#ce78ff}
.player-name{margin-top:12px;font-size:17px}
.score{font-size:26px;margin-top:7px}
.progress{
  width:45px;height:4px;border-radius:10px;
  margin:12px auto 0;background:var(--blue);
  box-shadow:0 0 9px var(--blue);
}
.opponent .progress{background:var(--purple);box-shadow:0 0 9px var(--purple)}
.board{
  width:min(390px,100%);
  aspect-ratio:1;
  margin:0 auto;
  padding:14px;
  display:grid;
  grid-template-columns:repeat(3,1fr);
  gap:0;
  border:1px solid rgba(150,210,255,.48);
  border-radius:34px;
  background:rgba(8,23,49,.42);
  box-shadow:inset 0 0 25px rgba(70,160,255,.10),0 0 25px rgba(70,150,255,.10);
  overflow:hidden;
}
.cell{
  display:flex;
  align-items:center;
  justify-content:center;
  border-right:1px solid rgba(130,190,255,.38);
  border-bottom:1px solid rgba(130,190,255,.38);
  cursor:pointer;
  transition:.2s ease;
}
.cell:nth-child(3n){border-right:0}
.cell:nth-child(n+7){border-bottom:0}
.cell:hover{background:rgba(100,170,255,.07)}
.cell.win { background:rgba(76, 175, 80, 0.25); box-shadow: inset 0 0 20px rgba(76, 175, 80, 0.4); }
.cell .symbol{font-size:70px}

/* Page states */
#gamePage { display: none; }
.room-page{ display:block; min-height:100%; }

.page-title{
  text-align:center;
  font-size:34px;
  font-weight:700;
  margin:30px 0 8px;
}
.page-subtitle{
  text-align:center;
  color:#9eb7d6;
  margin-bottom:34px;
}
.room-card{
  padding:24px;
  margin:0 auto 18px;
  width:min(410px,100%);
  border-radius:28px;
  background:rgba(15,31,59,.42);
  border:1px solid rgba(140,200,255,.3);
  box-shadow:inset 0 0 22px rgba(90,160,255,.08);
}
.room-card h2{font-size:20px;margin-bottom:9px}
.room-card p{color:#9eb7d6;font-size:14px;margin-bottom:18px}
input{
  width:100%;
  height:54px;
  border:1px solid rgba(150,205,255,.3);
  border-radius:16px;
  outline:none;
  color:white;
  background:rgba(5,17,36,.5);
  padding:0 16px;
  font-size:17px;
  text-transform: uppercase;
  text-align: center;
}
input:disabled { opacity: 0.5; }

.btn{
  width:100%;
  height:54px;
  margin-top:12px;
  border:1px solid rgba(130,195,255,.42);
  border-radius:17px;
  color:white;
  background:linear-gradient(135deg,rgba(48,145,255,.25),rgba(157,77,255,.22));
  box-shadow:0 0 18px rgba(65,145,255,.12),inset 0 0 14px rgba(255,255,255,.05);
  cursor:pointer;
  font-size:16px;
  font-weight:650;
  transition: all 0.2s ease;
}
.btn:active{ transform: scale(0.96); }
.btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; background: rgba(30,30,40,0.5); border-color: rgba(255,255,255,0.1); }
.btn.secondary{background:rgba(20,35,63,.45)}

.room-code{
  text-align:center;
  font-size:36px;
  letter-spacing:7px;
  margin:14px 0;
  color: #42aaff;
  text-shadow: 0 0 15px rgba(66, 170, 255, 0.5);
}
.back{
  display:block;
  width:max-content;
  margin:28px auto 0;
  color:#9fcaff;
  cursor:pointer;
}
@media(max-width:430px){
  .app{padding:28px 18px 32px;min-height:700px}
  .top-space{height:85px}
  .player{width:108px;min-height:150px}
  .symbol{font-size:58px}
  .cell .symbol{font-size:58px}
}
</style>
</head>
<body>

<main class="app">

  <!-- CREATE / JOIN ROOM PAGE -->
  <section id="roomPage" class="room-page">
    <div class="page-title">Game Room</div>
    <div class="page-subtitle">Create a room or join your friend's game</div>

    <div class="room-card">
      <h2>Create Room</h2>
      <p>Generate a private room code and share it with your opponent.</p>
      <button id="createBtn" class="btn" onclick="createRoom()">Create New Room</button>
      <div id="createdRoom"></div>
    </div>

    <div class="room-card">
      <h2>Join Room</h2>
      <p>Enter the room code shared by your opponent.</p>
      <input id="roomInput" maxlength="4" placeholder="Enter 4-letter code">
      <button id="joinBtn" class="btn" onclick="joinRoom()">Join Game</button>
    </div>
  </section>

  <!-- GAME PAGE -->
  <section id="gamePage">
    <div class="top-space" style="height: 40px; margin-bottom: 20px; text-align: center; color: #9eb7d6; font-weight: bold; letter-spacing: 2px;">
      ROOM: <span id="gameRoomCodeDisplay" style="color: #fff;">----</span>
    </div>

    <div class="status" id="gameStatus">Waiting for connection...</div>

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
    <span class="back" id="leaveBtn" onclick="leaveGame()">← Leave Room</span>
  </section>

</main>

<script>
// --- WEBSOCKET CONNECTION ---
const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
const wsUrl = `${protocol}//${window.location.host}/ws`;
const ws = new WebSocket(wsUrl);

// Heartbeat to keep Render server awake mid-game
setInterval(() => {
    if (ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ action: "ping" }));
    }
}, 30000); 

// --- GAME STATE ---
let mySymbol = "";
let currentTurn = "";
let isGameActive = false;
let myWins = 0;
let opponentWins = 0;

// --- DOM ELEMENTS ---
const boardEl = document.getElementById("board");
const gameStatus = document.getElementById("gameStatus");
let cells = [];

function initBoard() {
  boardEl.innerHTML = "";
  cells = [];
  for(let i = 0; i < 9; i++) {
    const cell = document.createElement("div");
    cell.className = "cell";
    cell.onclick = () => makeMove(i);
    boardEl.appendChild(cell);
    cells.push(cell);
  }
}
initBoard();

function showRooms(){
  document.getElementById("gamePage").style.display="none";
  document.getElementById("roomPage").style.display="block";
}
function showGame(){
  document.getElementById("roomPage").style.display="none";
  document.getElementById("gamePage").style.display="block";
}

// --- ACTIONS ---
function createRoom(){ 
  // Disable buttons so user cannot join their own room or spam create
  document.getElementById("createBtn").disabled = true;
  document.getElementById("joinBtn").disabled = true;
  document.getElementById("roomInput").disabled = true;
  ws.send(JSON.stringify({ action: "create" })); 
}

function joinRoom(){
  const code = document.getElementById("roomInput").value.trim().toUpperCase();
  if(code.length > 0) {
    document.getElementById("joinBtn").disabled = true;
    document.getElementById("createBtn").disabled = true;
    ws.send(JSON.stringify({ action: "join", room: code }));
  }
}

function makeMove(index){
  if (isGameActive && currentTurn === mySymbol && !cells[index].hasChildNodes()) {
    ws.send(JSON.stringify({ action: "move", cell: index }));
  }
}

function restartGame(){ 
  ws.send(JSON.stringify({ action: "restart" })); 
}

function leaveGame(){
  location.reload(); 
}

// --- SERVER MESSAGE HANDLING ---
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);

  if (data.type === "room_created") {
    document.getElementById("createBtn").style.display = "none";
    document.getElementById("createdRoom").innerHTML = `
      <div class="room-code">${data.room}</div>
      <p style="text-align:center;margin:0;color:#ce78ff;margin-bottom:15px;">Waiting for opponent to join...</p>
      <button class="btn secondary" onclick="leaveGame()" style="height:45px; font-size:14px;">Cancel Room</button>
    `;
    mySymbol = data.symbol;
  } 
  
  else if (data.type === "start") {
    mySymbol = data.symbol;
    currentTurn = data.turn;
    isGameActive = true;
    
    const youMark = document.getElementById("youSymbolMark");
    const oppMark = document.getElementById("opponentSymbolMark");
    
    if(mySymbol === "X"){
      youMark.className = "symbol x"; youMark.textContent = "×";
      oppMark.className = "symbol o"; oppMark.textContent = "○";
    } else {
      youMark.className = "symbol o"; youMark.textContent = "○";
      oppMark.className = "symbol x"; oppMark.textContent = "×";
    }

    document.getElementById("gameRoomCodeDisplay").textContent = data.room;
    
    updateStatusText();
    initBoard(); 
    document.getElementById("restartBtn").style.display = "none";
    document.getElementById("leaveBtn").style.display = "block";
    showGame();
  } 
  
  else if (data.type === "update") {
    currentTurn = data.turn;
    updateBoardUI(data.board);
    
    if (data.winner) {
      isGameActive = false;
      if (data.winner === "Draw") {
        gameStatus.textContent = "It's a Draw!";
        gameStatus.style.color = "#9eb7d6";
      } else {
        if (data.winner === mySymbol) {
          gameStatus.textContent = "You Won! 🎉";
          gameStatus.style.color = "#42aaff";
          myWins++;
          document.getElementById("youScore").textContent = myWins;
        } else {
          gameStatus.textContent = "Opponent Won";
          gameStatus.style.color = "#c36cff";
          opponentWins++;
          document.getElementById("opponentScore").textContent = opponentWins;
        }
        data.combo.forEach(idx => cells[idx].classList.add("win"));
      }
      document.getElementById("restartBtn").style.display = "block";
      document.getElementById("leaveBtn").style.display = "none";
    } else {
      updateStatusText();
    }
  } 
  
  else if (data.type === "restart") {
    isGameActive = true;
    currentTurn = data.turn;
    initBoard();
    updateStatusText();
    document.getElementById("restartBtn").style.display = "none";
    document.getElementById("leaveBtn").style.display = "block";
  } 
  
  else if (data.type === "error") { 
    alert(data.message); 
    // Re-enable buttons if they failed to join a room
    document.getElementById("joinBtn").disabled = false;
    document.getElementById("createBtn").disabled = false;
  } 
  
  else if (data.type === "opponent_left") {
    alert("Opponent disconnected.");
    location.reload(); 
  }
};

function updateStatusText() {
  if (currentTurn === mySymbol) {
    gameStatus.textContent = "Your Turn";
    gameStatus.style.color = "#42aaff"; 
    gameStatus.style.textShadow = "0 0 10px rgba(66, 170, 255, 0.4)";
  } else {
    gameStatus.textContent = "Opponent's Turn";
    gameStatus.style.color = "#c36cff"; 
    gameStatus.style.textShadow = "0 0 10px rgba(195, 108, 255, 0.4)";
  }
}

function updateBoardUI(boardArray) {
  boardArray.forEach((value, i) => {
    if (value && !cells[i].hasChildNodes()) {
      const s = document.createElement("div");
      s.className = "symbol " + (value === "X" ? "x" : "o");
      s.textContent = value === "X" ? "×" : "○";
      cells[i].appendChild(s);
    }
  });
}
</script>
</body>
</html>
"""

# === Server Game Logic ===
rooms = {}

def generate_room_code(length=4):
    while True:
        code = ''.join(random.choices(string.ascii_uppercase, k=length))
        if code not in rooms:
            return code

def check_win(board):
    combos = [(0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6)]
    for a, b, c in combos:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], [a, b, c]
    if None not in board:
        return "Draw", []
    return None, []

@app.get("/")
async def serve_html():
    return HTMLResponse(HTML_CONTENT)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    current_room = None
    player_symbol = None

    try:
        while True:
            req = await websocket.receive_json()
            action = req.get("action")

            if action == "ping":
                continue # Keep connection alive

            if action == "create":
                if current_room:
                    await websocket.send_json({"type": "error", "message": "You are already in a room."})
                    continue
                
                code = generate_room_code()
                current_room = code
                player_symbol = "X"
                rooms[code] = {
                    "players": [{"ws": websocket, "symbol": "X"}],
                    "board": [None] * 9,
                    "turn": "X",
                    "game_active": False # Don't allow moves until P2 joins
                }
                await websocket.send_json({"type": "room_created", "room": code, "symbol": "X"})

            elif action == "join":
                if current_room:
                    await websocket.send_json({"type": "error", "message": "You are already in a room."})
                    continue

                code = req.get("room", "").upper()
                if code not in rooms:
                    await websocket.send_json({"type": "error", "message": "Room not found."})
                    continue
                
                room = rooms[code]
                if len(room["players"]) >= 2:
                    await websocket.send_json({"type": "error", "message": "Room is full."})
                    continue
                
                # Double-check this exact connection isn't somehow joining its own room
                if any(p["ws"] == websocket for p in room["players"]):
                    await websocket.send_json({"type": "error", "message": "You are already in this room!"})
                    continue

                current_room = code
                player_symbol = "O"
                room["players"].append({"ws": websocket, "symbol": "O"})
                room["game_active"] = True
                
                p1_ws = room["players"][0]["ws"]
                await p1_ws.send_json({"type": "start", "turn": "X", "symbol": "X", "room": code})
                await websocket.send_json({"type": "start", "turn": "X", "symbol": "O", "room": code})

            elif action == "move":
                if not current_room or current_room not in rooms: 
                    continue
                
                room = rooms[current_room]
                
                # Prevent any moves if game is not active (e.g. waiting for P2 or game over)
                if not room.get("game_active"):
                    continue

                cell = req.get("cell")
                # Strict type-checking to prevent server crashing from bad Index
                if isinstance(cell, int) and 0 <= cell <= 8:
                    if room["turn"] == player_symbol and room["board"][cell] is None:
                        room["board"][cell] = player_symbol
                        winner, combo = check_win(room["board"])
                        
                        if winner:
                            room["game_active"] = False # Lock the board

                        next_turn = "O" if player_symbol == "X" else "X"
                        room["turn"] = next_turn

                        for p in room["players"]:
                            await p["ws"].send_json({
                                "type": "update", "board": room["board"],
                                "turn": next_turn, "winner": winner, "combo": combo
                            })

            elif action == "restart":
                if not current_room or current_room not in rooms: 
                    continue
                
                room = rooms[current_room]
                # Only restart if the game is over
                if not room.get("game_active"):
                    room["board"] = [None] * 9
                    room["turn"] = "X"
                    room["game_active"] = True
                    for p in room["players"]:
                        await p["ws"].send_json({"type": "restart", "board": room["board"], "turn": "X"})

    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"Error handling socket: {e}")
    finally:
        # Secure cleanup when someone disconnects
        if current_room and current_room in rooms:
            room = rooms[current_room]
            for p in room["players"]:
                if p["ws"] != websocket:
                    try:
                        await p["ws"].send_json({"type": "opponent_left"})
                    except Exception:
                        pass
            del rooms[current_room]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
