GAME_NAME = "Neon Snake"
GAME_TYPE = "solo"
GAME_LOGO = "🐍"

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>LucidXO - Snake</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;touch-action:none;}
body{min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:20px;color:#eaf5ff;font-family:Inter,sans-serif;background:radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%),#030914;}
h1 { font-size: 32px; margin-bottom: 5px; text-shadow: 0 0 15px rgba(76,175,80,0.5); }
.score-board { display:flex; justify-content:space-between; width:min(400px, 100%); margin-bottom: 15px; font-size: 18px; font-weight: bold; color: #9eb7d6; }
.canvas-container { padding: 15px; background:linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48)); border:1px solid rgba(180,220,255,.35); border-radius:24px; backdrop-filter:blur(24px); box-shadow:inset 0 0 35px rgba(100,170,255,.08); }
canvas { background: rgba(0,0,0,0.5); border-radius: 12px; box-shadow: inset 0 0 20px rgba(0,0,0,0.8); display:block; }
.btn{width:min(400px,100%);height:54px;margin-top:20px;border:1px solid rgba(76,175,80,.42);border-radius:17px;color:white;background:linear-gradient(135deg,rgba(76,175,80,.25),rgba(56,142,60,.22));cursor:pointer;font-size:16px;font-weight:bold;}
.back-link{display:block;margin-top:20px;color:#9fcaff;text-decoration:none;}
</style>
</head>
<body>
  <h1>Neon Snake</h1>
  <div class="score-board">
    <div>Score: <span id="score">0</span></div>
    <div>Best: <span id="highScore">0</span></div>
  </div>
  <div class="canvas-container">
    <canvas id="gameCanvas" width="300" height="300"></canvas>
  </div>
  <button class="btn" onclick="resetGame()">Restart Game</button>
  <a href="/" class="back-link">← Arcade Lobby</a>

  <!-- VISIBLE BANNER AD -->
  <div style="margin-top: 25px; text-align: center; width: 100%; display: flex; justify-content: center; overflow: hidden;">
      <script async="async" data-cfasync="false" src="https://pl30883922.effectivecpmnetwork.com/785233c8a66c1be0a3944ecc0e606963/invoke.js"></script>
      <div id="container-785233c8a66c1be0a3944ecc0e606963"></div>
  </div>

<!-- BACKGROUND POPUNDER AD -->
<script src="https://pl30883923.effectivecpmnetwork.com/38/b9/7c/38b97c2c3cb3e56a40c90059b676e3c0.js"></script>

<script>
const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const gridSize = 15, tileCount = 20;

let snake = [], appleX = 15, appleY = 15, dx = 0, dy = 0, score = 0, highScore = 0;
let gameLoop, gameActive = false;

function resetGame() {
  snake = [{x: 10, y: 10}]; dx = 0; dy = 0; score = 0;
  document.getElementById("score").textContent = score;
  placeApple();
  if(gameLoop) clearInterval(gameLoop);
  gameActive = true;
  gameLoop = setInterval(drawGame, 150);
}

function placeApple() {
  appleX = Math.floor(Math.random() * tileCount);
  appleY = Math.floor(Math.random() * tileCount);
  if(snake.some(segment => segment.x === appleX && segment.y === appleY)) placeApple();
}

function drawGame() {
  if(!gameActive) return;

  const head = {x: snake[0].x + dx, y: snake[0].y + dy};
  
  if(dx !== 0 || dy !== 0) {
    if(head.x < 0 || head.x >= tileCount || head.y < 0 || head.y >= tileCount || snake.some(s => s.x === head.x && s.y === head.y)) {
      gameActive = false;
      alert("Game Over! Score: " + score);
      return;
    }
    snake.unshift(head);
    if(head.x === appleX && head.y === appleY) {
      score += 10;
      document.getElementById("score").textContent = score;
      if(score > highScore) { highScore = score; document.getElementById("highScore").textContent = highScore; }
      placeApple();
    } else { snake.pop(); }
  }

  ctx.fillStyle = "rgba(0,0,0,1)";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = "#ff4d6d";
  ctx.shadowBlur = 15; ctx.shadowColor = "#ff4d6d";
  ctx.beginPath(); ctx.arc(appleX * gridSize + gridSize/2, appleY * gridSize + gridSize/2, gridSize/2.2, 0, Math.PI*2); ctx.fill();

  ctx.fillStyle = "#4caf50"; ctx.shadowColor = "#4caf50";
  snake.forEach((segment, index) => {
    if(index === 0) ctx.fillStyle = "#81c784";
    else ctx.fillStyle = "#4caf50";
    ctx.fillRect(segment.x * gridSize + 1, segment.y * gridSize + 1, gridSize - 2, gridSize - 2);
  });
  ctx.shadowBlur = 0; 
}

document.addEventListener("keydown", e => {
  if(e.key === "ArrowUp" && dy !== 1) { dx = 0; dy = -1; }
  else if(e.key === "ArrowDown" && dy !== -1) { dx = 0; dy = 1; }
  else if(e.key === "ArrowLeft" && dx !== 1) { dx = -1; dy = 0; }
  else if(e.key === "ArrowRight" && dx !== -1) { dx = 1; dy = 0; }
});

let touchStartX = 0, touchStartY = 0;
document.addEventListener('touchstart', e => {
  touchStartX = e.changedTouches[0].screenX;
  touchStartY = e.changedTouches[0].screenY;
}, {passive: false});

document.addEventListener('touchend', e => {
  let dxTouch = e.changedTouches[0].screenX - touchStartX;
  let dyTouch = e.changedTouches[0].screenY - touchStartY;
  if(Math.abs(dxTouch) > Math.abs(dyTouch)) {
    if(dxTouch > 30 && dx !== -1) { dx = 1; dy = 0; }
    else if(dxTouch < -30 && dx !== 1) { dx = -1; dy = 0; }
  } else {
    if(dyTouch > 30 && dy !== -1) { dx = 0; dy = 1; }
    else if(dyTouch < -30 && dy !== 1) { dx = 0; dy = -1; }
  }
}, {passive: false});

resetGame();
</script>
</body>
</html>
"""
