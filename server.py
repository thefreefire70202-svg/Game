import os
import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse

# Import our game modules
from games import tictactoe, connect4

app = FastAPI()

# === ARCADE LOBBY UI ===
LOBBY_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Liquid Arcade</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{
  min-height:100vh; display:flex; flex-direction:column; align-items:center; justify-content:center;
  background: radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),
              radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%), #030914;
  color: #eaf5ff; font-family: Inter, sans-serif; padding: 20px; text-align: center;
}
.arcade-card{
  background: linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48));
  border: 1px solid rgba(180,220,255,.35); border-radius: 34px; padding: 40px;
  backdrop-filter: blur(24px); box-shadow: inset 0 0 35px rgba(100,170,255,.08);
  width: 100%; max-width: 450px;
}
h1 { font-size: 36px; margin-bottom: 10px; text-shadow: 0 0 20px rgba(66,170,255,0.5); }
p { color: #9eb7d6; margin-bottom: 30px; }
.btn {
  display: block; width: 100%; padding: 18px; margin-bottom: 15px; border-radius: 18px;
  background: linear-gradient(135deg,rgba(48,145,255,.25),rgba(157,77,255,.22));
  border: 1px solid rgba(130,195,255,.42); color: white; text-decoration: none;
  font-size: 18px; font-weight: bold; transition: transform 0.2s;
}
.btn:active { transform: scale(0.96); }
.btn-alt { background: rgba(20,35,63,.45); border-color: rgba(205,120,255,.38); }
</style>
</head>
<body>
  <div class="arcade-card">
    <h1>Liquid Arcade</h1>
    <p>Choose a game to play with a friend.</p>
    <a href="/tictactoe" class="btn">Play Tic Tac Toe</a>
    <a href="/connect4" class="btn btn-alt">Play Connect 4</a>
  </div>
</body>
</html>
"""

# --- HTTP Routes ---
@app.get("/")
async def serve_lobby():
    return HTMLResponse(LOBBY_HTML)

@app.get("/tictactoe")
async def serve_ttt():
    return HTMLResponse(tictactoe.HTML_CONTENT)

@app.get("/connect4")
async def serve_c4():
    return HTMLResponse(connect4.HTML_CONTENT)

# --- WebSocket Routes ---
@app.websocket("/ws/tictactoe")
async def ws_ttt(websocket: WebSocket):
    await tictactoe.handle_websocket(websocket)

@app.websocket("/ws/connect4")
async def ws_c4(websocket: WebSocket):
    await connect4.handle_websocket(websocket)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
