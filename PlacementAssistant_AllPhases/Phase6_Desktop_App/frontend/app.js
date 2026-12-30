const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const post = (path, body) => api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

let lastAnalysis = null;

async function api(path, options = {}) {
  const res = await fetch(path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Server error. Check the terminal running uvicorn.");
  return data;
}

function busy(btn, on, label) {
  btn.disabled = on;
  if (on) { btn.dataset.label = btn.textContent; btn.textContent = label; }
  else btn.textContent = btn.dataset.label || btn.textContent;
}

// ---------------- Tabs ----------------
function showTab(name) {
  document.querySelectorAll(".tab").forEach((t) => {
    const on = t.dataset.tab === name;
    t.classList.toggle("active", on);
    t.setAttribute("aria-selected", on);
  });
  document.querySelectorAll(".page").forEach((p) => { p.hidden = p.id !== `page-${name}`; });
  if (name === "jobs") document.querySelector('[data-tab="jobs"] .dot').hidden = true;
  window.scrollTo(0, 0);
}
document.querySelectorAll(".tab").forEach((t) => t.addEventListener("click", () => showTab(t.dataset.tab)));
document.querySelectorAll("[data-go]").forEach((b) => b.addEventListener("click", () => showTab(b.dataset.go)));

// ---------------- Setup ----------------
async function init() {
  try {
    const h = await api("/api/health");
    $("aiStatus").textContent = h.ai_enabled ? `AI on (${h.ai_provider})` : "AI off (rule-based)";
    $("aiStatus").classList.toggle("on", h.ai_enabled);
  } catch { $("aiStatus").textContent = "Server offline"; }

  const roles = await api("/api/roles").catch(() => []);
  const opts = roles.map((r) => `<option value="${esc(r)}">${esc(r)}</option>`).join("");
  $("role").insertAdjacentHTML("beforeend", opts);
  $("interviewRole").innerHTML = opts;
  document.querySelectorAll(".role-select").forEach((sel) => { sel.innerHTML = opts; });
}

// ---------------- File pick ----------------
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

// ---------------- Resume analysis ----------------
$("analyzeBtn").addEventListener("click", async () => {
  busy($("analyzeBtn"), true, "Analyzing…");
  $("checkError").textContent = "";
  const form = new FormData();
  form.append("file", $("file").files[0]);
  form.append("role", $("role").value);
  try {
    lastAnalysis = await api("/api/analyze", { method: "POST", body: form });
    renderResults(lastAnalysis);
  } catch (err) {
    $("checkError").textContent = err.message;
  } finally {
    busy($("analyzeBtn"), false);
  }
});

const chips = (list, cls) => list && list.length
  ? list.map((s) => `<span class="chip ${cls}">${esc(s)}</span>`).join("")
  : `<span class="none">None</span>`;

function renderResults(d) {
  const { ats, gap, certificates, resume, auto_detected } = d;
  $("results").hidden = false;

  // score ring: colour by band
  const color = ats.score >= 75 ? "var(--accent)" : ats.score >= 50 ? "var(--amber)" : "var(--red)";
  $("ringFill").style.stroke = color;
  $("ringFill").style.strokeDashoffset = 326.7;
  requestAnimationFrame(() => requestAnimationFrame(() => {
    $("ringFill").style.strokeDashoffset = 326.7 * (1 - ats.score / 100);
    $("matchBar").style.width = `${ats.match_percent}%`;
  }));
  $("matchBar").style.width = "0";
  countUp($("scoreNum"), ats.score);

  $("roleLine").textContent = ats.role + (auto_detected ? " (auto-detected)" : "");
  $("matchPct").textContent = `${ats.match_percent}%`;
  const names = { keywords: ["Keywords", 50], sections: ["Sections", 20], contact: ["Contact details", 10], action_verbs: ["Action verbs", 10], length: ["Length", 10] };
  $("breakdown").innerHTML = Object.entries(ats.breakdown)
    .map(([k, v]) => `<tr><td>${names[k][0]}</td><td>${v} / ${names[k][1]}</td></tr>`).join("");

  $("matched").innerHTML = chips(ats.matched_skills, "have");
  $("learnFirst").innerHTML = chips(gap.learn_first, "miss");
  $("learnNext").innerHTML = chips(gap.learn_next, "later");
  $("readiness").textContent = `Role readiness: ${gap.readiness_percent}% (${gap.coverage} skills)`;
  $("tips").innerHTML = ats.tips.length ? ats.tips.map((t) => `<li>${esc(t)}</li>`).join("") : "<li>No major issues found.</li>";
  $("certs").innerHTML = certificates.length
    ? certificates.map((c) => `<li><strong>${esc(c.name)}</strong>${c.source === "ai" ? '<span class="tag">AI</span>' : ""}<small>${esc(c.provider)} · ${esc(c.cost)} · for ${esc(c.skill)}</small></li>`).join("")
    : "<li>No preset certificates for your skill gaps. Turn AI on for more suggestions.</li>";

  const info = { Name: resume.name, Email: resume.email, Phone: resume.phone, LinkedIn: resume.linkedin,
    GitHub: resume.github, Sections: resume.sections.join(", "), "Word count": resume.word_count };
  $("resumeInfo").innerHTML = Object.entries(info).map(([k, v]) => `<tr><th>${k}</th><td>${esc(v || "Not found")}</td></tr>`).join("");

  renderJobs(d);
  document.querySelectorAll(".needs-resume").forEach((e) => { e.hidden = true; });
  $("linkedinBtn").hidden = false;
  $("linkedinResult").innerHTML = ""; $("linkedinError").textContent = "";
  document.querySelector('[data-tab="jobs"] .dot').hidden = false;
  $("interviewRole").value = ats.role;
  document.querySelectorAll(".role-select").forEach((sel) => { sel.value = ats.role; });
  $("coverForm").hidden = false;
  $("roadmapHint").textContent = "Personalised: the plan covers only the skills missing from your resume for this role.";
}

function countUp(el, target) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { el.textContent = target; return; }
  const start = performance.now();
  const step = (t) => {
    const p = Math.min((t - start) / 900, 1);
    el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

// ---------------- Job matches ----------------
function renderJobs({ top_roles, ats }) {
  $("topJobs").innerHTML = (top_roles || []).map((r, i) => `
    <li class="job">
      <div class="job-head"><span class="job-rank">${i + 1}</span><strong>${esc(r.role)}</strong><span class="job-fit">${r.fit_percent}% fit</span></div>
      <div class="bar"><div class="bar-fill" style="width:${r.fit_percent}%"></div></div>
      ${r.missing_required.length
        ? `<p class="job-miss">Missing: ${esc(r.missing_required.join(", "))}</p>`
        : `<p class="job-miss ok">All required skills found</p>`}
      <div class="job-links">
        ${Object.entries(r.links).map(([site, url]) => `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(site)} ↗</a>`).join("")}
        ${r.role === ats.role ? '<span class="tag">current role</span>' : `<button class="link-btn" data-role="${esc(r.role)}">Analyze for this role</button>`}
      </div>
    </li>`).join("");
}

$("topJobs").addEventListener("click", (e) => {
  const btn = e.target.closest(".link-btn");
  if (!btn) return;
  $("role").value = btn.dataset.role;
  showTab("resume");
  $("analyzeBtn").click();
});

// ---------------- LinkedIn ----------------
const copyRow = (text) => `<div class="copy-row"><p>${esc(text)}</p><button class="copy-btn" data-copy="${esc(text)}">Copy</button></div>`;

$("linkedinBtn").addEventListener("click", async () => {
  busy($("linkedinBtn"), true, "Generating…");
  $("linkedinError").textContent = "";
  try {
    const li = await post("/api/linkedin", { id: lastAnalysis.id });
    const mark = (d) => d === true ? '<span class="mark done">✓</span>' : d === false ? '<span class="mark todo">✗</span>' : '<span class="mark check">□</span>';
    $("linkedinResult").innerHTML = `
      <div class="card"><h3>Headline options ${li.source === "ai" ? '<span class="tag">AI</span>' : ""}</h3>${li.headlines.map(copyRow).join("")}</div>
      <div class="card"><h3>About section</h3>${copyRow(li.about)}</div>
      ${li.featured.length ? `<div class="card"><h3>Featured projects</h3>${li.featured.map((f) => copyRow(`${f.title}\n${f.description}`)).join("")}</div>` : ""}
      <div class="card"><h3>Skills to add (found on your resume)</h3><div class="chips">${chips(li.skills_to_add, "have")}</div></div>
      <div class="card"><h3>Profile checklist</h3><ul class="checklist">${li.checklist.map((c) =>
        `<li>${mark(c.done)}<span>${esc(c.item)}</span><small>${esc(c.tip)}</small></li>`).join("")}</ul></div>`;
  } catch (err) { $("linkedinError").textContent = err.message; }
  finally { busy($("linkedinBtn"), false); }
});

$("linkedinResult").addEventListener("click", async (e) => {
  const b = e.target.closest(".copy-btn");
  if (!b) return;
  try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = "Copied"; }
  catch { b.textContent = "Select & copy"; }
  setTimeout(() => { b.textContent = "Copy"; }, 1500);
});

// ---------------- Resume rewriter ----------------
$("loadLinesBtn").addEventListener("click", async () => {
  $("rewriteError").textContent = "";
  if (!lastAnalysis) { $("rewriteError").textContent = "Analyze your resume first, or type your lines."; return; }
  try {
    const { lines } = await api(`/api/resume-lines/${lastAnalysis.id}`);
    if (!lines.length) { $("rewriteError").textContent = "No project or experience lines found. Type them instead."; return; }
    $("rewriteInput").value = lines.join("\n");
  } catch (err) { $("rewriteError").textContent = err.message; }
});

$("rewriteBtn").addEventListener("click", async () => {
  const lines = $("rewriteInput").value.split("\n").map((l) => l.trim()).filter(Boolean);
  if (!lines.length) { $("rewriteError").textContent = "Enter at least one line."; return; }
  busy($("rewriteBtn"), true, "Rewriting…");
  $("rewriteError").textContent = "";
  try {
    const data = await post("/api/rewrite", { lines, role: $("rewriteRole").value });
    $("rewriteResult").innerHTML = data.bullets.map((b) => `
      <div class="card rw-item">
        <p class="before"><b>Before:</b> ${esc(b.original)}</p>
        ${copyRow(b.improved)}
        <p class="why">${esc(b.why)}</p>
      </div>`).join("") + (data.source === "ai" ? "" : '<p class="muted">Rule-based mode. Turn AI on for full rewrites.</p>');
  } catch (err) { $("rewriteError").textContent = err.message; }
  finally { busy($("rewriteBtn"), false); }
});

// ---------------- Learning roadmap ----------------
$("roadmapBtn").addEventListener("click", async () => {
  busy($("roadmapBtn"), true, "Planning…");
  $("roadmapError").textContent = "";
  try {
    const data = await post("/api/roadmap", {
      role: $("roadmapRole").value, weeks: Number($("roadmapWeeks").value), id: lastAnalysis ? lastAnalysis.id : null,
    });
    if (!data.weeks.length) { $("roadmapResult").innerHTML = `<div class="empty">${esc(data.note)}</div>`; return; }
    $("roadmapResult").innerHTML = data.weeks.map((w) => `
      <li>
        <span class="week-dot">${w.week}</span>
        <div class="week-card">
          <p class="muted">Week ${w.week}</p>
          <h4>${esc(w.focus)}</h4>
          ${w.topics.length ? `<ul>${w.topics.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>` : ""}
          ${w.practice ? `<p class="practice"><b>Practice:</b> ${esc(w.practice)}</p>` : ""}
          ${w.resources.length ? `<div class="res">${w.resources.map((r) => r.url
            ? `<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.name)} ↗</a>`
            : `<span>${esc(r.name)}</span>`).join("")}</div>` : ""}
        </div>
      </li>`).join("");
  } catch (err) { $("roadmapError").textContent = err.message; }
  finally { busy($("roadmapBtn"), false); }
});

// ---------------- Cover letter ----------------
$("coverBtn").addEventListener("click", async () => {
  const company = $("coverCompany").value.trim();
  if (!company) { $("coverError").textContent = "Enter the company name."; return; }
  busy($("coverBtn"), true, "Writing…");
  $("coverError").textContent = "";
  try {
    const d = await post("/api/cover-letter", { id: lastAnalysis.id, company, role: $("coverRole").value, tone: $("coverTone").value });
    $("coverResult").innerHTML = `
      <div class="card letter-card">
        <div class="letter-head">
          <h3>Cover letter ${d.source === "ai" ? '<span class="tag">AI</span>' : '<span class="tag">template</span>'}</h3>
          <button class="copy-btn" id="copyLetter">Copy letter</button>
        </div>
        <p class="muted">Subject</p>
        ${copyRow(d.subject)}
        <textarea id="letterText" aria-label="Cover letter (editable)">${esc(d.letter)}</textarea>
        <p class="muted">You can edit the letter above before copying.</p>
      </div>`;
  } catch (err) { $("coverError").textContent = err.message; }
  finally { busy($("coverBtn"), false); }
});

// Copy buttons anywhere on the page (headlines, bullets, subject, letter)
document.addEventListener("click", async (e) => {
  const b = e.target.closest(".copy-btn");
  if (!b || b.closest("#linkedinResult")) return;           // LinkedIn has its own handler
  const text = b.id === "copyLetter" ? $("letterText").value : b.dataset.copy;
  const label = b.textContent;
  try { await navigator.clipboard.writeText(text); b.textContent = "Copied"; }
  catch { b.textContent = "Select & copy"; }
  setTimeout(() => { b.textContent = label; }, 1500);
});

// ---------------- Interview ----------------
$("interviewBtn").addEventListener("click", async () => {
  busy($("interviewBtn"), true, "Loading…");
  $("interviewError").textContent = "";
  const role = $("interviewRole").value;
  const same = lastAnalysis && lastAnalysis.ats.role === role;
  try {
    const data = await post("/api/interview", {
      role, skills: same ? lastAnalysis.ats.matched_skills : [], missing: same ? lastAnalysis.gap.learn_first : [],
    });
    $("questions").innerHTML = data.questions.map((q) =>
      `<li><details><summary>${esc(q.question)} <span class="tag">${esc(q.type)}</span></summary><p>${esc(q.hint)}</p></details></li>`).join("");
  } catch (err) { $("interviewError").textContent = err.message; }
  finally { busy($("interviewBtn"), false); }
});

// ---------------- Company ----------------
async function lookupCompany() {
  const name = $("companyInput").value.trim();
  if (!name) { $("companyError").textContent = "Enter a company name."; return; }
  busy($("companyBtn"), true, "Searching…");
  $("companyError").textContent = "";
  try {
    const c = await post("/api/company", { name });
    if (c.error) { $("companyResult").innerHTML = ""; $("companyError").textContent = c.error; return; }
    const list = (arr) => (arr || []).map((x) => `<li>${esc(x)}</li>`).join("");
    $("companyResult").innerHTML = `
      <div class="card company-card">
        <h2>${esc(c.name)} <span class="tag">${esc(c.source)}</span></h2>
        <p class="muted">${esc(c.type)} · ${esc(c.headquarters)}</p>
        <h4>Hiring exam</h4><p>${esc(c.hiring_exam)}</p>
        <h4>Selection process</h4><ol>${list(c.process)}</ol>
        <h4>Fresher roles</h4><div class="chips">${chips(c.fresher_roles, "later")}</div>
        <h4>Skills tested</h4><div class="chips">${chips(c.focus_skills, "have")}</div>
        <h4>Preparation tip</h4><p>${esc(c.tips)}</p>
      </div>`;
  } catch (err) { $("companyError").textContent = err.message; }
  finally { busy($("companyBtn"), false); }
}
$("companyBtn").addEventListener("click", lookupCompany);
$("companyInput").addEventListener("keydown", (e) => { if (e.key === "Enter") lookupCompany(); });

init();
