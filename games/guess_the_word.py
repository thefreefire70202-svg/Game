GAME_NAME = "Guess the Word"
GAME_TYPE = "solo"
GAME_LOGO = "🅰️"

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LucidXO - Guess the Word</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:20px;color:#eaf5ff;font-family:Inter,sans-serif;background:radial-gradient(circle at 18% 15%,rgba(0,120,255,.18),transparent 32%),radial-gradient(circle at 85% 85%,rgba(160,50,255,.18),transparent 34%),#030914;}
h1 { font-size: 32px; margin-bottom: 20px; text-shadow: 0 0 15px rgba(195,108,255,0.5); }
.board{display:grid;grid-template-rows:repeat(6,1fr);gap:8px;margin-bottom:20px;}
.row{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;}
.tile{width:55px;height:55px;border:2px solid rgba(255,255,255,0.2);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:bold;text-transform:uppercase;background:rgba(255,255,255,0.05);transition:all 0.4s;}
.tile.correct{background:rgba(76,175,80,0.6);border-color:#4caf50;box-shadow:0 0 15px rgba(76,175,80,0.4);}
.tile.present{background:rgba(255,193,7,0.6);border-color:#ffc107;box-shadow:0 0 15px rgba(255,193,7,0.4);}
.tile.absent{background:rgba(255,255,255,0.1);border-color:rgba(255,255,255,0.1);}
.keyboard{display:flex;flex-direction:column;gap:8px;width:min(450px,100%);}
.key-row{display:flex;justify-content:center;gap:6px;}
.key{background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:8px;color:white;font-weight:bold;cursor:pointer;padding:15px 10px;flex:1;text-align:center;text-transform:uppercase;user-select:none;}
.key:active{transform:scale(0.95);}
.key.wide{flex:1.5;}
.back-link{display:block;margin-top:30px;color:#9fcaff;text-decoration:none;}
.toast{position:absolute;top:20%;background:rgba(0,0,0,0.8);padding:15px 25px;border-radius:10px;font-weight:bold;display:none;border:1px solid rgba(255,255,255,0.2);}
</style>
</head>
<body>
  <h1>Guess the Word</h1>
  <div class="board" id="board"></div>
  <div class="keyboard" id="keyboard"></div>
  <a href="/" class="back-link">← Arcade Lobby</a>
  <div id="toast" class="toast"></div>

<script>
const words = ["GHOST","GLASS","PLANT","WATER","SPACE","HEART","SMART","LIGHT","NIGHT","TRACK","MAGIC","LUCID"];
const targetWord = words[Math.floor(Math.random() * words.length)];
let currentRow = 0, currentTile = 0, isGameOver = false;
const board = document.getElementById('board');

for(let i=0; i<6; i++){
  const row = document.createElement('div'); row.className = 'row';
  for(let j=0; j<5; j++){
    const tile = document.createElement('div'); tile.className = 'tile';
    tile.id = `r${i}c${j}`; row.appendChild(tile);
  }
  board.appendChild(row);
}

const keys = [['Q','W','E','R','T','Y','U','I','O','P'],['A','S','D','F','G','H','J','K','L'],['ENTER','Z','X','C','V','B','N','M','DEL']];
const kb = document.getElementById('keyboard');
keys.forEach(rowKeys => {
  const row = document.createElement('div'); row.className = 'key-row';
  rowKeys.forEach(key => {
    const btn = document.createElement('div'); btn.className = 'key'; btn.textContent = key;
    if(key === 'ENTER' || key === 'DEL') btn.classList.add('wide');
    btn.onclick = () => handleInput(key);
    row.appendChild(btn);
  });
  kb.appendChild(row);
});

function showToast(msg) {
  const t = document.getElementById('toast'); t.textContent = msg; t.style.display = 'block';
}

function handleInput(key) {
  if(isGameOver) return;
  if(key === 'DEL') {
    if(currentTile > 0) { currentTile--; document.getElementById(`r${currentRow}c${currentTile}`).textContent = ''; }
  } else if(key === 'ENTER') {
    if(currentTile === 5) checkRow();
  } else if(currentTile < 5) {
    document.getElementById(`r${currentRow}c${currentTile}`).textContent = key; currentTile++;
  }
}

document.addEventListener('keydown', e => {
  if(e.key === 'Backspace') handleInput('DEL');
  else if(e.key === 'Enter') handleInput('ENTER');
  else if(/^[A-Za-z]$/.test(e.key)) handleInput(e.key.toUpperCase());
});

function checkRow() {
  let guess = "";
  for(let i=0; i<5; i++) guess += document.getElementById(`r${currentRow}c${i}`).textContent;
  
  for(let i=0; i<5; i++) {
    const tile = document.getElementById(`r${currentRow}c${i}`);
    const letter = guess[i];
    setTimeout(() => {
      if(targetWord[i] === letter) tile.classList.add('correct');
      else if(targetWord.includes(letter)) tile.classList.add('present');
      else tile.classList.add('absent');
    }, i * 200); 
  }
  
  setTimeout(() => {
    if(guess === targetWord) { showToast("Genius! Reload to play again."); isGameOver = true; }
    else if(currentRow === 5) { showToast(`Game Over! Word was ${targetWord}`); isGameOver = true; }
    else { currentRow++; currentTile = 0; }
  }, 1200);
}
</script>
</body>
</html>
"""
