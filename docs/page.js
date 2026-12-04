const SECONDS_PER_LINE = 2.8;

// ---------- the lyrics at the top ----------

const lyrics = document.getElementById("lyrics");
const lineButtons = [...lyrics.querySelectorAll("button")];
const playButton = document.getElementById("play");
const englishButton = document.getElementById("english");
let currentLine = 2;
let lineTimer = null;

function showCurrentLine(index) {
  currentLine = index;
  lineButtons.forEach((button, position) => button.classList.toggle("current", position === index));
}

function setPlaying(isPlaying) {
  clearInterval(lineTimer);
  lineTimer = isPlaying
    ? setInterval(() => showCurrentLine((currentLine + 1) % lineButtons.length), SECONDS_PER_LINE * 1000)
    : null;
  playButton.textContent = isPlaying ? "Pause" : "Play";
}

playButton.addEventListener("click", () => setPlaying(lineTimer === null));
englishButton.addEventListener("click", () => {
  const isShown = lyrics.classList.toggle("all-english");
  englishButton.setAttribute("aria-pressed", isShown);
});
lineButtons.forEach((button, index) => button.addEventListener("click", () => {
  lineButtons.forEach((other) => other.classList.toggle("revealed", other === button));
  showCurrentLine(index);
  if (lineTimer !== null) setPlaying(true); // the clicked line gets its full time
}));
lineButtons[currentLine].classList.add("revealed");
showCurrentLine(currentLine);

// ---------- the line around the page ----------

const progressLine = document.querySelector(".page-progress path");

function drawBorder() {
  const right = document.documentElement.clientWidth - 2;
  const bottom = window.innerHeight - 2;
  progressLine.setAttribute("d", `M${right / 2} 2H${right}V${bottom}H2V2Z`);
  showProgress();
}

function showProgress() {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  const share = scrollable > 0 ? Math.min(window.scrollY / scrollable, 1) : 0;
  progressLine.style.strokeDasharray = `${share} 2`;
}

window.addEventListener("scroll", showProgress, { passive: true });
window.addEventListener("resize", drawBorder);
drawBorder();

// ---------- copying commands ----------

document.querySelectorAll(".copy").forEach((button) => button.addEventListener("click", async () => {
  const commands = button.parentElement.querySelector("code");
  try {
    await navigator.clipboard.writeText(commands.textContent);
    button.textContent = "Copied";
  } catch {
    getSelection().selectAllChildren(commands);
    button.textContent = "Selected, press Ctrl+C";
  }
  setTimeout(() => { button.textContent = "Copy commands"; }, 2500);
}));
