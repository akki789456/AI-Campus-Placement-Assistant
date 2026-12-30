const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

async function api(path, options = {}) {
  const res = await fetch(path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Server error. Check the terminal running uvicorn.");
  return data;
}

// ---------- Setup ----------
async function init() {
  try {
    await api("/api/health");
    $("serverStatus").textContent = "Server online";
    $("serverStatus").classList.add("on");
  } catch { $("serverStatus").textContent = "Server offline"; }

  const roles = await api("/api/roles").catch(() => []);
  $("role").insertAdjacentHTML("beforeend",
    roles.map((r) => `<option value="${esc(r)}">${esc(r)}</option>`).join(""));
}

// ---------- File pick / drag and drop ----------
function setFile(file) {
  if (!file) return;
  const dt = new DataTransfer(); dt.items.add(file); $("file").files = dt.files;
  $("fileName").textContent = file.name;
  $("analyzeBtn").disabled = false;
  $("checkError").textContent = "";
}
$("file").addEventListener("change", (e) => setFile(e.target.files[0]));
["dragover", "dragenter"].forEach((ev) => $("drop").addEventListener(ev, (e) => { e.preventDefault(); $("drop").classList.add("over"); }));
["dragleave", "drop"].forEach((ev) => $("drop").addEventListener(ev, () => $("drop").classList.remove("over")));
$("drop").addEventListener("drop", (e) => { e.preventDefault(); setFile(e.dataTransfer.files[0]); });

// ---------- Resume check ----------
$("analyzeBtn").addEventListener("click", async () => {
  const btn = $("analyzeBtn");
  btn.disabled = true; btn.textContent = "Checking…"; $("checkError").textContent = "";
  const form = new FormData();
  form.append("file", $("file").files[0]);
  form.append("role", $("role").value);
  try {
    renderResults(await api("/api/analyze", { method: "POST", body: form }));
  } catch (err) {
    $("checkError").textContent = err.message;
  } finally {
    btn.disabled = false; btn.textContent = "Check my resume";
  }
});

const chips = (list, cls) => list.length
  ? list.map((s) => `<span class="chip ${cls}">${esc(s)}</span>`).join("")
  : `<span class="empty">None</span>`;

function renderResults({ ats, gap, resume, auto_detected }) {
  $("results").hidden = false;
  animateNumber($("scoreNum"), ats.score);
  $("roleLine").textContent = `${ats.role}${auto_detected ? " (auto-detected)" : ""}`;
  $("matchPct").textContent = `${ats.match_percent}%`;
  $("matchBar").style.width = "0";
  requestAnimationFrame(() => requestAnimationFrame(() => { $("matchBar").style.width = `${ats.match_percent}%`; }));

  const labels = { keywords: ["Keywords", 50], sections: ["Sections", 20], contact: ["Contact", 10], action_verbs: ["Action verbs", 10], length: ["Length", 10] };
  $("breakdown").innerHTML = Object.entries(ats.breakdown)
    .map(([k, v]) => `<div><strong>${v}/${labels[k][1]}</strong>${labels[k][0]}</div>`).join("");

  $("matched").innerHTML = chips(ats.matched_skills, "have");
  $("learnFirst").innerHTML = chips(gap.learn_first, "miss");
  $("learnNext").innerHTML = chips(gap.learn_next, "later");
  $("readiness").textContent = `Role readiness: ${gap.readiness_percent}% (${gap.coverage} skills)`;
  $("tips").innerHTML = ats.tips.length ? ats.tips.map((t) => `<li>${esc(t)}</li>`).join("") : "<li>Your resume covers the basics well.</li>";

  const info = { Name: resume.name, Email: resume.email, Phone: resume.phone, LinkedIn: resume.linkedin,
    GitHub: resume.github, Sections: resume.sections.join(", "), Words: resume.word_count };
  $("resumeInfo").innerHTML = Object.entries(info).map(([k, v]) => `<dt>${k}</dt><dd>${esc(v || "Not found")}</dd>`).join("");

  $("results").scrollIntoView({ behavior: "smooth", block: "start" });
}

function animateNumber(el, target) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { el.textContent = target; return; }
  const start = performance.now();
  const step = (t) => {
    const p = Math.min((t - start) / 900, 1);
    el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

init();
