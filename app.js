const themeBtn = document.getElementById("theme");
if (localStorage.theme === "dark" || (!localStorage.theme && matchMedia("(prefers-color-scheme: dark)").matches)) {
  document.documentElement.classList.add("dark");
}
themeBtn.addEventListener("click", () => {
  localStorage.theme = document.documentElement.classList.toggle("dark") ? "dark" : "light";
});

document.querySelectorAll(".tabs button").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tabs button, .fw").forEach(el => el.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("fw-" + btn.dataset.fw).classList.add("active");
  });
});

if (document.getElementById("step")) {
const Q = id => document.getElementById("q-" + id);
const desc = document.getElementById("step-desc");

// Each step: [description, mutation of queue state]
const steps = [
  ["Script starts: the whole script is one task on the call stack.", s => s.stack = ["<script>"]],
  ["console.log('A') runs synchronously.", s => s.out.push("A: sync")],
  ["setTimeout schedules a callback in the task queue (timer task source).", s => s.task.push("B: timeout cb")],
  ["Promise.then queues a microtask.", s => s.micro.push("C: then cb")],
  ["requestAnimationFrame registers a callback for the next rendering step, not a task queue.", s => s.raf.push("D: rAF cb")],
  ["queueMicrotask adds another microtask.", s => s.micro.push("E: microtask")],
  ["console.log('F') runs synchronously. The script task ends and the stack empties.", s => { s.out.push("F: sync"); s.stack = []; }],
  ["Microtask checkpoint: drain ALL microtasks. C runs first (FIFO).", s => s.out.push(s.micro.shift().replace(" cb", "") + "")],
  ["E runs. Microtask queue empty. (Vue's nextTick flush and React's sync-lane flush happen here.)", s => s.out.push(s.micro.shift())],
  ["Rendering opportunity (refresh driver tick): rAF callbacks run, then style → layout → paint.", s => s.out.push(s.raf.shift().replace(" cb", " (before paint)"))],
  ["Next loop iteration: take one task, the timer callback B. (React Scheduler's MessageChannel slices run as tasks like this.)", s => s.out.push(s.task.shift().replace(" timeout cb", " task"))],
  ["Done. Run order: sync → microtasks → (render) → tasks.", () => {}],
];

let state, i;
function reset() {
  state = { stack: [], micro: [], task: [], raf: [], out: [] };
  i = 0;
  desc.innerHTML = "Press <b>Step</b> to walk through the loop.";
  render();
}
function render() {
  for (const k of ["stack", "micro", "task", "raf", "out"]) {
    Q(k).innerHTML = state[k].map(x => `<li>${x}</li>`).join("");
  }
}
document.getElementById("step").addEventListener("click", () => {
  if (i >= steps.length) return;
  const [text, fn] = steps[i++];
  fn(state);
  desc.textContent = `Step ${i}/${steps.length}: ${text}`;
  render();
});
document.getElementById("reset").addEventListener("click", reset);
document.getElementById("real").addEventListener("click", () => {
  reset();
  const log = m => { state.out.push(m); render(); };
  log("A: sync");
  setTimeout(() => log("B: task"), 0);
  Promise.resolve().then(() => log("C: microtask"));
  requestAnimationFrame(() => log("D: rAF (before paint)"));
  queueMicrotask(() => log("E: microtask"));
  log("F: sync");
  desc.textContent = "Ran natively in this browser. Compare the order with the stepped version.";
});
reset();
}
document.addEventListener("click", e => {
  for (const d of document.querySelectorAll("details.dd[open]")) {
    if (!d.contains(e.target)) d.open = false;
  }
});
