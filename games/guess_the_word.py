import json
import random
import string
from fastapi import WebSocket, WebSocketDisconnect

# Update metadata so the Arcade Hub automatically moves it to the Multiplayer section!
GAME_NAME = "Word Duel"
GAME_TYPE = "multiplayer"
GAME_LOGO = "🔠"

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LucidXO - Word Duel</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:20px;color:#eaf5ff;font-family:Inter,sans-serif;background:radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%),#030914;overflow-x:hidden;}
.app{width:min(520px,100%);padding:30px 20px;border:1px solid rgba(180,220,255,.35);border-radius:34px;background:linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48));backdrop-filter:blur(24px);box-shadow:inset 0 0 35px rgba(100,170,255,.08);}
h1 { font-size: 32px; text-align:center; margin-bottom: 20px; text-shadow: 0 0 15px rgba(195,108,255,0.5); }
.status{width:100%;height:60px;display:flex;align-items:center;justify-content:center;border-radius:24px;background:rgba(20,39,73,.38);font-size:20px;font-weight:bold;margin-bottom:20px;text-align:center;padding:0 10px;}

/* Form Elements */
.room-card{padding:20px;margin-bottom:18px;border-radius:28px;background:rgba(15,31,59,.42);border:1px solid rgba(140,200,255,.3);}
input, select, .btn{width:100%;height:50px;border-radius:16px;font-size:16px;margin-top:10px;outline:none;}
input, select{background:rgba(0,0,0,.5);color:white;text-align:center;border:1px solid rgba(255,255,255,.2);}
.btn{background:linear-gradient(135deg,rgba(48,145,255,.25),rgba(157,77,255,.22));color:white;border:none;font-weight:bold;cursor:pointer;transition:transform 0.2s;}
.btn:active{transform:scale(0.96);}
.btn:disabled{opacity:0.5;}

/* Game Boards */
.board-section { margin-bottom: 25px; }
.board-title { font-size: 14px; color: #9eb7d6; margin-bottom: 8px; text-align: center; text-transform: uppercase; letter-spacing: 1px; }
.row{display:flex;justify-content:center;gap:8px;}

/* Tiles & Animations */
.tile{width:50px;height:50px;border:2px solid rgba(255,255,255,0.2);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:bold;text-transform:uppercase;background:rgba(255,255,255,0.05);transition: transform 0.4s ease-in-out, background 0.4s, border-color 0.4s; cursor:pointer;}
.tile.interactive:hover { background: rgba(255,255,255,0.15); }
.tile.selected { border-color: #42aaff; box-shadow: 0 0 15px rgba(66,170,255,0.6); background: rgba(66,170,255,0.2); transform: scale(1.05); }
.tile.correct{background:rgba(76,175,80,0.7);border-color:#4caf50;box-shadow:0 0 15px rgba(76,175,80,0.4);}
.tile.wrong{background:rgba(244,67,54,0.7);border-color:#f44336;box-shadow:0 0 15px rgba(244,67,54,0.4);}
.tile.locked { pointer-events: none; }

/* Keyboard */
.keyboard{display:flex;flex-direction:column;gap:8px;margin-top:10px;}
.key-row{display:flex;justify-content:center;gap:6px;}
.key{background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:8px;color:white;font-weight:bold;cursor:pointer;height:45px;display:flex;align-items:center;justify-content:center;flex:1;text-transform:uppercase;user-select:none;transition:background 0.2s;}
.key:active{background:rgba(255,255,255,0.3);transform:scale(0.95);}

.back-link{display:block;margin-top:20px;color:#9fcaff;text-decoration:none;text-align:center;}
#setupPage, #gamePage { display: none; }
</style>
</head>
<body>
<main class="app">
  <!-- ROOM LOBBY -->
  <section id="roomPage">
    <h1>Word Duel</h1>
    <div class="room-card">
      <h2 style="font-size:18px;margin-bottom:10px;">Create Room</h2>
      <select id="wordLength">
        <option value="4">4 Letter Word</option>
        <option value="5" selected>5 Letter Word</option>
        <option value="6">6 Letter Word</option>
        <option value="7">7 Letter Word</option>
      </select>
      <button id="createBtn" class="btn" onclick="createRoom()">Create Room</button>
      <div id="createdRoom" style="text-align:center;margin-top:15px;font-size:24px;color:#42aaff;letter-spacing:4px;"></div>
    </div>
    <div class="room-card">
      <h2 style="font-size:18px;margin-bottom:10px;">Join Room</h2>
      <input id="roomInput" maxlength="4" placeholder="Enter 4-Letter Code">
      <button id="joinBtn" class="btn" onclick="joinRoom()">Join Game</button>
    </div>
    <a href="/" class="back-link">← Arcade Lobby</a>
  </section>

  <!-- SETUP PHASE (Pick your word) -->
  <section id="setupPage">
    <h1>Set Your Word</h1>
    <div class="status" id="setupStatus">Choose your secret word!</div>
    <div class="room-card">
      <p style="text-align:center;color:#9eb7d6;margin-bottom:10px;">Your word must be exactly <span id="lenDisplay"></span> letters.</p>
      <input id="secretWordInput" type="text" style="text-transform:uppercase; font-size:24px; letter-spacing:5px;">
      <button id="setWordBtn" class="btn" onclick="setSecretWord()">Lock it in</button>
    </div>
  </section>

  <!-- GAME PHASE -->
  <section id="gamePage">
    <div class="status" id="gameStatus">Connecting...</div>
    
    <!-- Area where you guess THEIR word -->
    <div class="board-section">
      <div class="board-title">Opponent's Word (Click to Guess)</div>
      <div class="row" id="oppWordRow"></div>
    </div>

    <!-- Area where they guess YOUR word -->
    <div class="board-section">
      <div class="board-title">Your Secret Word</div>
      <div class="row" id="myWordRow"></div>
    </div>

    <div class="keyboard" id="keyboard"></div>
    <button id="restartBtn" class="btn" style="display:none;margin-top:20px;" onclick="ws.send(JSON.stringify({action:'restart'}))">Play Again</button>
    <a href="/guess_the_word" class="back-link">← Leave Room</a>
  </section>
</main>

<script>
const ws = new WebSocket(`${window.location.protocol==="https:"?"wss:":"ws:"}//${window.location.host}/ws/guess_the_word`);
setInterval(() => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ action: "ping" })); }, 30000); 

let myId = "", isMyTurn = false, wordLength = 5, isGameOver = false;
let selectedBoxIndex = -1;
let mySecretWord = "";

// ---------------- UI ROUTING ----------------
function showScreen(id) {
  document.getElementById('roomPage').style.display = 'none';
  document.getElementById('setupPage').style.display = 'none';
  document.getElementById('gamePage').style.display = 'none';
  document.getElementById(id).style.display = 'block';
}

// ---------------- ACTIONS ----------------
function createRoom() {
  wordLength = parseInt(document.getElementById('wordLength').value);
  document.getElementById('createBtn').disabled = true;
  document.getElementById('joinBtn').disabled = true;
  ws.send(JSON.stringify({ action: 'create', length: wordLength }));
}

function joinRoom() {
  const code = document.getElementById('roomInput').value.trim().toUpperCase();
  if(code) {
    document.getElementById('joinBtn').disabled = true;
    document.getElementById('createBtn').disabled = true;
    ws.send(JSON.stringify({ action: 'join', room: code }));
  }
}

function setSecretWord() {
  const word = document.getElementById('secretWordInput').value.trim().toUpperCase();
  if(word.length !== wordLength) {
    alert(`Word must be exactly ${wordLength} letters long!`);
    return;
  }
  mySecretWord = word;
  document.getElementById('setWordBtn').disabled = true;
  document.getElementById('secretWordInput').disabled = true;
  document.getElementById('setupStatus').textContent = "Waiting for opponent...";
  ws.send(JSON.stringify({ action: 'set_word', word: word }));
}

function selectBox(index) {
  if(!isMyTurn || isGameOver) return;
  // Deselect previous
  if(selectedBoxIndex !== -1) {
    document.getElementById(`opp-box-${selectedBoxIndex}`).classList.remove('selected');
  }
  // Select new if it's not already correct
  const box = document.getElementById(`opp-box-${index}`);
  if(!box.classList.contains('correct')) {
    selectedBoxIndex = index;
    box.classList.add('selected');
  }
}

function handleKeyClick(key) {
  if(!isMyTurn || isGameOver || selectedBoxIndex === -1) return;
  
  const box = document.getElementById(`opp-box-${selectedBoxIndex}`);
  box.classList.remove('selected');
  
  // Send guess to server
  ws.send(JSON.stringify({ action: 'guess', index: selectedBoxIndex, letter: key }));
  selectedBoxIndex = -1; // Reset selection
}

// Build Keyboard
const keys = [['Q','W','E','R','T','Y','U','I','O','P'],['A','S','D','F','G','H','J','K','L'],['Z','X','C','V','B','N','M']];
const kb = document.getElementById('keyboard');
keys.forEach(rowKeys => {
  const row = document.createElement('div'); row.className = 'key-row';
  rowKeys.forEach(key => {
    const btn = document.createElement('div'); btn.className = 'key'; btn.textContent = key;
    btn.onclick = () => handleKeyClick(key);
    row.appendChild(btn);
  });
  kb.appendChild(row);
});

// Flip Animation Helper
function animateFlip(boxEl, letter, isCorrect, isOpponentBoard) {
  boxEl.style.transform = "rotateX(90deg)";
  setTimeout(() => {
    boxEl.textContent = letter;
    if(isCorrect) {
      boxEl.className = "tile correct locked";
    } else {
      boxEl.className = "tile wrong locked";
    }
    boxEl.style.transform = "rotateX(0deg)";
    
    // If it's wrong, wait a moment to show the red letter, then flip back to empty!
    if(!isCorrect) {
      setTimeout(() => {
        boxEl.style.transform = "rotateX(90deg)";
        setTimeout(() => {
            boxEl.textContent = isOpponentBoard ? mySecretWord[parseInt(boxEl.dataset.idx)] : "";
            boxEl.className = isOpponentBoard ? "tile locked" : "tile interactive";
            boxEl.style.transform = "rotateX(0deg)";
        }, 300);
      }, 1500); // 1.5 seconds of shame
    }
  }, 300);
}

// ---------------- SERVER COMMUNICATION ----------------
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === "room_created") {
    document.getElementById("createdRoom").textContent = data.room;
    wordLength = data.length;
  } 
  
  else if (data.type === "setup") {
    wordLength = data.length;
    myId = data.me;
    document.getElementById('lenDisplay').textContent = wordLength;
    document.getElementById('secretWordInput').maxLength = wordLength;
    showScreen('setupPage');
  } 
  
  else if (data.type === "start") {
    isGameOver = false;
    isMyTurn = (data.turn === myId);
    
    // Build Boards
    const oppRow = document.getElementById('oppWordRow');
    const myRow = document.getElementById('myWordRow');
    oppRow.innerHTML = ''; myRow.innerHTML = '';
    
    for(let i=0; i<wordLength; i++) {
        // Opponent's boxes (Interactive for you to click)
        const oppBox = document.createElement('div');
        oppBox.className = 'tile interactive';
        oppBox.id = `opp-box-${i}`;
        oppBox.onclick = () => selectBox(i);
        oppRow.appendChild(oppBox);
        
        // Your boxes (Read-only, shows your word)
        const myBox = document.createElement('div');
        myBox.className = 'tile locked';
        myBox.id = `my-box-${i}`;
        myBox.dataset.idx = i;
        myBox.textContent = mySecretWord[i];
        myRow.appendChild(myBox);
    }
    
    updateStatus();
    showScreen('gamePage');
  } 
  
  else if (data.type === "guess_result") {
    isMyTurn = (data.next_turn === myId);
    
    if(data.guesser === myId) {
        // I guessed a letter on THEIR board
        const box = document.getElementById(`opp-box-${data.index}`);
        animateFlip(box, data.letter, data.correct, false);
    } else {
        // Opponent guessed a letter on MY board
        const box = document.getElementById(`my-box-${data.index}`);
        animateFlip(box, data.letter, data.correct, true);
    }
    
    if(data.winner) {
        isGameOver = true;
        isMyTurn = false;
        setTimeout(() => {
            const status = document.getElementById("gameStatus");
            if(data.winner === myId) {
                status.textContent = "You Cracked The Word! 🎉";
                status.style.color = "#4caf50";
            } else {
                status.textContent = "Opponent Won 😢";
                status.style.color = "#f44336";
            }
            document.getElementById("restartBtn").style.display = "block";
        }, 1800); // Wait for animations to finish
    } else {
        setTimeout(updateStatus, 1800); // Wait for animations before changing text
    }
  }
  
  else if (data.type === "restart") {
      // Go back to setup screen for a new word
      document.getElementById('setWordBtn').disabled = false;
      document.getElementById('secretWordInput').disabled = false;
      document.getElementById('secretWordInput').value = "";
      document.getElementById('setupStatus').textContent = "Choose a new secret word!";
      document.getElementById("restartBtn").style.display = "none";
      showScreen('setupPage');
  }
  
  else if (data.type === "error") {
      alert(data.message);
  }
  
  else if (data.type === "opponent_left") {
      alert("Opponent disconnected.");
      location.reload();
  }
};

function updateStatus() {
    if(isGameOver) return;
    const status = document.getElementById("gameStatus");
    if(isMyTurn) {
        status.textContent = "Your Turn: Select a box!";
        status.style.color = "#42aaff";
    } else {
        status.textContent = "Opponent is guessing...";
        status.style.color = "#c36cff";
    }
}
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
                if current_room: continue
                length = int(req.get("length", 5))
                code = ''.join(random.choices(string.ascii_uppercase, k=4))
                current_room, player_id = code, "P1"
                
                rooms[code] = {
                    "length": length,
                    "P1": {"ws": websocket, "secret": None, "progress": [None]*length},
                    "P2": None,
                    "turn": None,
                    "active": False
                }
                await websocket.send_json({"type": "room_created", "room": code, "length": length})

            elif action == "join":
                if current_room: continue
                code = req.get("room", "").upper()
                if code in rooms and rooms[code]["P2"] is None:
                    current_room, player_id = code, "P2"
                    length = rooms[code]["length"]
                    rooms[code]["P2"] = {"ws": websocket, "secret": None, "progress": [None]*length}
                    
                    # Coin flip for who goes first
                    rooms[code]["turn"] = "P1" if random.choice([True, False]) else "P2"
                    
                    # Send both players to the Setup Phase
                    await rooms[code]["P1"]["ws"].send_json({"type": "setup", "length": length, "me": "P1"})
                    await websocket.send_json({"type": "setup", "length": length, "me": "P2"})
                else:
                    await websocket.send_json({"type": "error", "message": "Room full or not found."})

            elif action == "set_word":
                if not current_room: continue
                room = rooms[current_room]
                word = req.get("word", "").upper()
                
                if len(word) == room["length"]:
                    room[player_id]["secret"] = word
                    
                    # Check if both players have locked in their words
                    if room["P1"]["secret"] and room["P2"]["secret"]:
                        room["active"] = True
                        await room["P1"]["ws"].send_json({"type": "start", "turn": room["turn"]})
                        await room["P2"]["ws"].send_json({"type": "start", "turn": room["turn"]})

            elif action == "guess":
                if not current_room: continue
                room = rooms[current_room]
                
                if room["active"] and room["turn"] == player_id:
                    idx = int(req.get("index"))
                    letter = req.get("letter", "").upper()
                    
                    opp_id = "P2" if player_id == "P1" else "P1"
                    
                    # Ensure they aren't guessing an already correct box
                    if room[player_id]["progress"][idx] is not None:
                        continue
                        
                    # Check if the guess is correct
                    is_correct = (room[opp_id]["secret"][idx] == letter)
                    if is_correct:
                        room[player_id]["progress"][idx] = letter
                        
                    # Check win condition
                    progress_word = "".join([c if c else "_" for c in room[player_id]["progress"]])
                    winner = player_id if progress_word == room[opp_id]["secret"] else None
                    
                    if winner:
                        room["active"] = False
                    
                    next_turn = opp_id if not winner else None
                    room["turn"] = next_turn
                    
                    # Send result to both players
                    payload = {
                        "type": "guess_result",
                        "guesser": player_id,
                        "index": idx,
                        "letter": letter,
                        "correct": is_correct,
                        "next_turn": next_turn,
                        "winner": winner
                    }
                    
                    await room["P1"]["ws"].send_json(payload)
                    await room["P2"]["ws"].send_json(payload)

            elif action == "restart":
                if not current_room: continue
                room = rooms[current_room]
                if not room["active"]:
                    # Reset states for setup phase
                    length = room["length"]
                    room["P1"]["secret"] = None
                    room["P1"]["progress"] = [None]*length
                    room["P2"]["secret"] = None
                    room["P2"]["progress"] = [None]*length
                    room["turn"] = "P1" if random.choice([True, False]) else "P2"
                    
                    await room["P1"]["ws"].send_json({"type": "restart"})
                    await room["P2"]["ws"].send_json({"type": "restart"})

    except WebSocketDisconnect: pass
    except Exception as e: print(f"Socket Error: {e}")
    finally:
        if current_room and current_room in rooms:
            for p_id in ["P1", "P2"]:
                p_data = rooms[current_room][p_id]
                if p_data and p_data["ws"] != websocket:
                    try: await p_data["ws"].send_json({"type": "opponent_left"})
                    except: pass
            del rooms[current_room]
