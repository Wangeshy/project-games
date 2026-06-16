const gameSelect = document.getElementById("game-select");
const difficultySelect = document.getElementById("difficulty-select");
const startBtn = document.getElementById("start-btn");
const playArea = document.getElementById("play-area");
const message = document.getElementById("message");
const memoryFlash = document.getElementById("memory-flash");
const guessInput = document.getElementById("guess-input");
const submitBtn = document.getElementById("submit-btn");
const result = document.getElementById("result");
const scoreEl = document.getElementById("score");

let currentGame = null;

async function postJSON(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return response.json();
}

startBtn.addEventListener("click", async () => {
  currentGame = Number(gameSelect.value);
  const difficulty = Number(difficultySelect.value);
  result.textContent = "";
  guessInput.value = "";
  memoryFlash.hidden = true;

  const data = await postJSON("/api/new-game", { game: currentGame, difficulty });
  if (data.error) {
    result.textContent = data.error;
    return;
  }

  playArea.hidden = false;

  if (currentGame === 1) {
    message.textContent = "Memorize the sequence!";
    memoryFlash.hidden = false;
    memoryFlash.textContent = data.sequence.join(", ");
    setTimeout(() => {
      memoryFlash.hidden = true;
    }, data.flash_ms);
  } else {
    message.textContent = data.message;
  }
});

submitBtn.addEventListener("click", async () => {
  let body;
  if (currentGame === 1) {
    body = { sequence: guessInput.value.split(",").map((n) => Number(n.trim())) };
  } else {
    body = { guess: guessInput.value };
  }

  const data = await postJSON("/api/guess", body);

  if (data.error) {
    result.textContent = data.error;
    return;
  }

  if (data.won) {
    result.textContent = "You won!";
    scoreEl.textContent = `Score: ${data.score}`;
  } else if (currentGame === 2 && data.hint) {
    result.textContent = `Not quite, try ${data.hint}.`;
  } else {
    result.textContent = "You lost!";
  }
});
