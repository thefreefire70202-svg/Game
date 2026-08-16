import os
import importlib
import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse

app = FastAPI()

loaded_games = []
games_dir = "games"

# Scan the games folder dynamically
for filename in os.listdir(games_dir):
    if filename.endswith(".py") and filename != "__init__.py":
        game_id = filename[:-3]
        module = importlib.import_module(f"{games_dir}.{game_id}")
        
        loaded_games.append({
            "id": game_id,
            "name": getattr(module, "GAME_NAME", game_id.replace("_", " ").title()),
            "type": getattr(module, "GAME_TYPE", "multiplayer"),
            "logo": getattr(module, "GAME_LOGO", "🎮"),
            "html": module.HTML_CONTENT,
            "ws_handler": getattr(module, "handle_websocket", None)
        })

def generate_lobby_html():
    # Filter games by type
    multi_games = [g for g in loaded_games if g["type"] == "multiplayer"]
    solo_games = [g for g in loaded_games if g["type"] == "solo"]

    def build_grid(games):
        if not games: return "<p style='color:rgba(255,255,255,0.5);'>More games coming soon...</p>"
        html = '<div class="grid">'
        for game in games:
            html += f'''
            <a href="/{game["id"]}" class="game-card">
                <div class="game-logo">{game["logo"]}</div>
                <div class="game-title">{game["name"]}</div>
            </a>
            '''
        html += '</div>'
        return html

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Liquid Arcade</title>
    <style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{
      min-height:100vh; background: radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),
      radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%), #030914;
      color: #eaf5ff; font-family: Inter, sans-serif; padding: 40px 20px;
    }}
    .container {{ max-width: 800px; margin: 0 auto; }}
    h1 {{ font-size: 42px; text-align: center; margin-bottom: 40px; text-shadow: 0 0 20px rgba(66,170,255,0.5); }}
    h2 {{ font-size: 24px; margin: 30px 0 15px; color: #9eb7d6; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 10px; }}
    
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
      gap: 20px;
    }}
    
    .game-card {{
      background: linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48));
      border: 1px solid rgba(180,220,255,.35);
      border-radius: 24px;
      aspect-ratio: 1;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      text-decoration: none; color: white; transition: all 0.3s ease;
      backdrop-filter: blur(24px); box-shadow: inset 0 0 20px rgba(100,170,255,.05);
    }}
    .game-card:hover {{
      transform: translateY(-5px) scale(1.02);
      border-color: rgba(66,170,255,0.8);
      box-shadow: 0 10px 20px rgba(0,0,0,0.3), inset 0 0 30px rgba(100,170,255,.15);
    }}
    .game-card:active {{ transform: scale(0.95); }}
    
    .game-logo {{ font-size: 50px; margin-bottom: 10px; filter: drop-shadow(0 0 10px rgba(255,255,255,0.2)); }}
    .game-title {{ font-weight: bold; font-size: 15px; text-align: center; padding: 0 10px; }}
    </style>
    </head>
    <body>
      <div class="container">
        <h1>Liquid Arcade</h1>
        
        <h2>⚔️ Play with Friends</h2>
        {build_grid(multi_games)}
        
        <h2>🎯 Solo Games</h2>
        {build_grid(solo_games)}
        
        <!-- ADSTERRA BANNER -->
        <div style="margin-top: 40px; text-align: center; width: 100%; display: flex; justify-content: center; overflow: hidden;">
            <script>
              atOptions = {{
                'key' : '984b718454fd5915707cd8199344d0e0',
                'format' : 'iframe',
                'height' : 50,
                'width' : 320,
                'params' : {{}}
              }};
            </script>
            <script src="https://www.highperformanceformat.com/984b718454fd5915707cd8199344d0e0/invoke.js"></script>
        </div>
        
      </div>
    </body>
    </html>
    """

@app.get("/")
async def serve_lobby():
    return HTMLResponse(generate_lobby_html())

def create_html_endpoint(html_content):
    async def endpoint(): return HTMLResponse(html_content)
    return endpoint

for game in loaded_games:
    app.add_api_route(f"/{game['id']}", endpoint=create_html_endpoint(game['html']), methods=["GET"])
    if game['ws_handler']:
        app.add_api_websocket_route(f"/ws/{game['id']}", endpoint=game['ws_handler'])

if __name__ == "__main__":
    print(f"[*] Loaded games: {[g['name'] for g in loaded_games]}")
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
