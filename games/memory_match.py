GAME_NAME = "Memory Match"
GAME_TYPE = "solo"
GAME_LOGO = "🧠"

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LucidXO - Memory Match</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:20px;color:#eaf5ff;font-family:Inter,sans-serif;background:radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%),#030914;}
h1 { font-size: 32px; margin-bottom: 5px; text-shadow: 0 0 15px rgba(66,170,255,0.5); }
p { color: #9eb7d6; margin-bottom: 20px; }
.board{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:20px;background:linear-gradient(135deg,rgba(35,65,110,.30),rgba(10,18,45,.48));border:1px solid rgba(180,220,255,.35);border-radius:24px;backdrop-filter:blur(24px);box-shadow:inset 0 0 35px rgba(100,170,255,.08);width:min(450px,100%);perspective:1000px;}
.card{aspect-ratio:1;position:relative;transform-style:preserve-3d;transition:transform 0.5s cubic-bezier(0.4, 0.2, 0.2, 1);cursor:pointer;}
.card.flipped{transform:rotateY(180deg);}
.face{position:absolute;width:100%;height:100%;backface-visibility:hidden;display:flex;align-items:center;justify-content:center;font-size:40px;border-radius:16px;border:1px solid rgba(255,255,255,0.1);}
.front{background:rgba(255,255,255,0.05);box-shadow:inset 0 0 10px rgba(255,255,255,0.05);}
.back{background:rgba(66,170,255,0.2);transform:rotateY(180deg);box-shadow:0 0 15px rgba(66,170,255,0.3);}
.card.matched .back {background:rgba(76,175,80,0.3);box-shadow:0 0 15px rgba(76,175,80,0.5);}
.btn{width:min(450px,100%);height:54px;margin-top:20px;border:1px solid rgba(130,195,255,.42);border-radius:17px;color:white;background:linear-gradient(135deg,rgba(48,145,255,.25),rgba(157,77,255,.22));cursor:pointer;font-size:16px;font-weight:bold;}
.back-link{display:block;margin-top:20px;color:#9fcaff;text-decoration:none;}
@media(max-width:400px){.face{font-size:30px;}}
</style>
</head>
<body>
  <h1>Memory Match</h1>
  <p>Moves: <span id="moves">0</span></p>
  <div class="board" id="board"></div>
  <button class="btn" onclick="startGame()">Restart Game</button>
  <a href="/" class="back-link">← Arcade Lobby</a>

  <!-- VISIBLE BANNER AD -->
  <div style="margin-top: 25px; text-align: center; width: 100%; display: flex; justify-content: center; overflow: hidden;">
      <script async="async" data-cfasync="false" src="https://pl30883922.effectivecpmnetwork.com/785233c8a66c1be0a3944ecc0e606963/invoke.js"></script>
      <div id="container-785233c8a66c1be0a3944ecc0e606963"></div>
  </div>

<!-- BACKGROUND POPUNDER AD -->
<script src="https://pl30883923.effectivecpmnetwork.com/38/b9/7c/38b97c2c3cb3e56a40c90059b676e3c0.js"></script>

<script>
const emojis = ['🚀','👽','👾','🤖','⚡','🔥','💎','🎲'];
let cards = [], flippedCards = [], moves = 0, matches = 0;
let lockBoard = false;

function startGame() {
  const board = document.getElementById('board');
  board.innerHTML = '';
  cards = [...emojis, ...emojis].sort(() => Math.random() - 0.5);
  flippedCards = []; moves = 0; matches = 0;
  document.getElementById('moves').textContent = moves;
  lockBoard = false;

  cards.forEach((emoji, index) => {
    const card = document.createElement('div');
    card.className = 'card';
    card.dataset.emoji = emoji;
    card.innerHTML = `<div class="face front"></div><div class="face back">${emoji}</div>`;
    card.onclick = () => flipCard(card);
    board.appendChild(card);
  });
}

function flipCard(card) {
  if (lockBoard || card === flippedCards[0] || card.classList.contains('matched')) return;
  card.classList.add('flipped');
  flippedCards.push(card);

  if (flippedCards.length === 2) {
    moves++;
    document.getElementById('moves').textContent = moves;
    checkForMatch();
  }
}

function checkForMatch() {
  const [c1, c2] = flippedCards;
  if (c1.dataset.emoji === c2.dataset.emoji) {
    c1.classList.add('matched'); c2.classList.add('matched');
    matches++;
    flippedCards = [];
    if(matches === emojis.length) setTimeout(() => alert(`You won in ${moves} moves!`), 500);
  } else {
    lockBoard = true;
    setTimeout(() => {
      c1.classList.remove('flipped'); c2.classList.remove('flipped');
      flippedCards = []; lockBoard = false;
    }, 1000);
  }
}
startGame();
</script>
</body>
</html>
"""
