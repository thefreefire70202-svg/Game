import json
import random
import string
from fastapi import WebSocket, WebSocketDisconnect

GAME_NAME = "Rock Paper Scissors"
GAME_TYPE = "multiplayer"
GAME_LOGO = "✊✋✌️"

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LucidXO - RPS</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{min-height:100vh;display:flex;justify-content:center;align-items:center;padding:18px;color:#eaf5ff;font-family:Inter,sans-serif;background:radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%),#030914;}
.app{width:min(520px,100%);min-height:600px;padding:34px;border:1px solid rgba(180,220,255,.35);border-radius:34px;background:linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48));backdrop-filter:blur(24px); display:flex; flex-direction:column;}
.status{width:100%;height:66px;display:flex;align-items:center;justify-content:center;border-radius:34px;background:rgba(20,39,73,.38);font-size:22px;font-weight:650;margin-bottom:30px;}
.weapons{display:flex;justify-content:space-between;gap:15px;margin-bottom:30px;}
.weapon{flex:1;aspect-ratio:1;border-radius:24px;background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.2);font-size:50px;display:flex;align-items:center;justify-content:center;cursor:pointer;transition:all 0.2s;}
.weapon:hover{background:rgba(255,255,255,0.1);transform:scale(1.05);}
.weapon:active{transform:scale(0.95);}
.weapon.selected{background:rgba(66,170,255,0.3);border-color:#42aaff;box-shadow:0 0 20px rgba(66,170,255,0.4);}
.arena{display:flex;justify-content:space-around;align-items:center;font-size:60px;min-height:150px;background:rgba(0,0,0,0.2);border-radius:20px;margin-bottom:20px;}
#gamePage{display:none; flex:1;} section{flex:1;}
.room-card{padding:24px;margin-bottom:18px;border-radius:28px;background:rgba(15,31,59,.42);border:1px solid rgba(140,200,255,.3);}
input, .btn{width:100%;height:54px;border-radius:16px;font-size:16px;margin-top:10px;}
input{background:rgba(0,0,0,.5);color:white;text-align:center;border:1px solid rgba(255,255,255,.2);}
.btn{background:linear-gradient(135deg,rgba(48,145,255,.25),rgba(157,77,255,.22));color:white;border:none;font-weight:bold;cursor:pointer;}
</style>
</head>
<body>
<main class="app">
  <section id="roomPage">
    <h1 style="text-align:center;margin-bottom:20px;">Rock Paper Scissors</h1>
    <div class="room-card"><button class="btn" onclick="ws.send(JSON.stringify({action:'create'}))">Create Room</button><div id="createdRoom" style="text-align:center;margin-top:10px;font-size:24px;"></div></div>
    <div class="room-card"><input id="roomInput" maxlength="4" placeholder="4-Letter Code"><button class="btn" onclick="ws.send(JSON.stringify({action:'join',room:document.getElementById('roomInput').value.trim().toUpperCase()}))">Join</button></div>
    <a href="/" style="display:block;text-align:center;color:#ccc;">← Arcade Lobby</a>
  </section>

  <section id="gamePage">
    <div class="status" id="gameStatus">Waiting for opponent...</div>
    <div class="arena">
      <div id="myMove">❓</div>
      <div style="font-size:30px">VS</div>
      <div id="oppMove">❓</div>
    </div>
    <div class="weapons">
      <div class="weapon" onclick="makeMove('R')">✊</div>
      <div class="weapon" onclick="makeMove('P')">✋</div>
      <div class="weapon" onclick="makeMove('S')">✌️</div>
    </div>
    <button id="restartBtn" class="btn" style="display:none;" onclick="ws.send(JSON.stringify({action:'restart'}))">Play Again</button>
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
const ws = new WebSocket(`${window.location.protocol==="https:"?"wss:":"ws:"}//${window.location.host}/ws/rock_paper_scissors`);
setInterval(() => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ action: "ping" })); }, 30000); 

let isGameActive = false, myChoice = "";
const emoji = {"R":"✊", "P":"✋", "S":"✌️"};

function makeMove(choice) {
  if(!isGameActive || myChoice) return;
  myChoice = choice;
  document.getElementById("myMove").textContent = emoji[choice];
  document.getElementById("gameStatus").textContent = "Waiting for opponent...";
  ws.send(JSON.stringify({action: "move", move: choice}));
}

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if(data.type === "room_created") document.getElementById("createdRoom").textContent = data.room;
  else if(data.type === "start") {
    isGameActive = true; myChoice = "";
    document.getElementById("myMove").textContent = "❓"; document.getElementById("oppMove").textContent = "❓";
    document.getElementById("gameStatus").textContent = "Make your choice!";
    document.getElementById("roomPage").style.display="none"; document.getElementById("gamePage").style.display="block";
  }
  else if(data.type === "result") {
    isGameActive = false;
    document.getElementById("oppMove").textContent = emoji[data.opp_move];
    if(data.winner === "Draw") document.getElementById("gameStatus").textContent = "It's a Tie!";
    else document.getElementById("gameStatus").textContent = data.winner === data.me ? "You Won! 🎉" : "You Lost 😢";
    document.getElementById("restartBtn").style.display="block";
  }
  else if(data.type === "restart") {
    isGameActive = true; myChoice = "";
    document.getElementById("myMove").textContent = "❓"; document.getElementById("oppMove").textContent = "❓";
    document.getElementById("gameStatus").textContent = "Make your choice!";
    document.getElementById("restartBtn").style.display="none";
  }
};
</script>
</body>
</html>
"""

rooms = {}

async def handle_websocket(websocket: WebSocket):
    await websocket.accept()
    current_room = None
    player_id = None

    try:
        while True:
            req = await websocket.receive_json()
            action = req.get("action")
            if action == "ping": continue
            
            if action == "create":
                code = ''.join(random.choices(string.ascii_uppercase, k=4))
                current_room, player_id = code, "P1"
                rooms[code] = {"P1": {"ws": websocket, "move": None}, "P2": None}
                await websocket.send_json({"type": "room_created", "room": code})
                
            elif action == "join":
                code = req.get("room", "").upper()
                if code in rooms and rooms[code]["P2"] is None:
                    current_room, player_id = code, "P2"
                    rooms[code]["P2"] = {"ws": websocket, "move": None}
                    await rooms[code]["P1"]["ws"].send_json({"type": "start"})
                    await websocket.send_json({"type": "start"})
                    
            elif action == "move":
                if not current_room: continue
                room = rooms[current_room]
                room[player_id]["move"] = req.get("move")
                
                if room["P1"]["move"] and room["P2"]["move"]:
                    m1, m2 = room["P1"]["move"], room["P2"]["move"]
                    winner = "Draw"
                    if (m1=="R" and m2=="S") or (m1=="P" and m2=="R") or (m1=="S" and m2=="P"): winner = "P1"
                    elif m1 != m2: winner = "P2"
                    
                    await room["P1"]["ws"].send_json({"type": "result", "winner": winner, "me": "P1", "opp_move": m2})
                    await room["P2"]["ws"].send_json({"type": "result", "winner": winner, "me": "P2", "opp_move": m1})
                    
            elif action == "restart":
                room = rooms[current_room]
                room["P1"]["move"] = None
                room["P2"]["move"] = None
                await room["P1"]["ws"].send_json({"type": "restart"})
                await room["P2"]["ws"].send_json({"type": "restart"})
                
    except WebSocketDisconnect: pass
