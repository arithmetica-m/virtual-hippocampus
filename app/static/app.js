// Memory panel app: two views -- the panel (#/) for the person, the family view (#/family).
const app = document.getElementById("app");
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const api = async (path, body) => {
  const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || "Something went wrong");
  return j;
};

function route() {
  if (location.hash.startsWith("#/family")) return family();
  return panel();
}
window.addEventListener("hashchange", route);
route();

// =====================================================================================
// The memory panel: one memory at a time, told first, then a gentle question.
// =====================================================================================
let cards = [], at = 0, orient = null;

async function panel() {
  const t = await api("/api/today");
  orient = t.orientation; cards = t.cards; at = 0;
  showCard();
}

function orientation() {
  const o = orient;
  const greet = o.part === "morning" ? "Good morning" : o.part === "afternoon" ? "Good afternoon" : "Good evening";
  return `<section class="orient" aria-label="Today">
    <div class="date">${esc(o.date)}</div>
    <div class="line">${greet}${o.name ? ", " + esc(o.name) : ""}.${o.place ? " You are at " + esc(o.place) + "." : ""}</div>
    ${o.visit ? `<div class="visit">${esc(o.visit.who)} is visiting ${esc(o.visit.when)}.</div>` : ""}
  </section>`;
}

function showCard() {
  if (at >= cards.length) return finished();
  const c = cards[at];
  const picture = c.photo
    ? `<img class="photo" src="/media/${esc(c.photo)}" alt="${esc(c.title)}">`
    : `<div class="placeholder" aria-hidden="true">${esc((c.title || "?").trim()[0])}</div>`;
  const when = [c.when, c.people ? "with " + c.people : ""].filter(Boolean).join(", ");
  app.innerHTML = `<div class="panel">
    ${orientation()}
    <section class="memory">
      ${picture}
      <h1>${esc(c.title)}</h1>
      <div class="when">${esc(when)}</div>
      ${c.story ? `<div class="story">${esc(c.story)}</div>` : ""}
      ${c.voice ? `<button class="big listen" id="listen">Hear ${esc(c.voice_by || "it")} tell it</button>
                   <audio id="voice" src="/media/${esc(c.voice)}" preload="auto"></audio>` : ""}
      <div class="ask">Does this feel familiar?</div>
      <div class="answers">
        <button class="big primary" id="yes">Yes</button>
        <button class="big secondary" id="no">Not today</button>
      </div>
    </section>
    <button class="corner" id="fam">Family</button>
  </div>`;
  const listen = document.getElementById("listen");
  if (listen) listen.onclick = () => document.getElementById("voice").play();
  document.getElementById("yes").onclick = () => answer(c, true);
  document.getElementById("no").onclick = () => answer(c, false);
  document.getElementById("fam").onclick = () => (location.hash = "#/family");
}

async function answer(c, familiar) {
  await api("/api/answer", { memory: c.id, familiar });
  // never "wrong": both answers get a warm reply, then one clear way forward
  const reply = familiar ? "Lovely." : "That's alright. It's a nice memory to look at.";
  app.querySelector(".ask").outerHTML = `<div class="reply">${reply}</div>`;
  app.querySelector(".answers").innerHTML = `<button class="big primary" id="next">${at + 1 < cards.length ? "Next" : "Finish"}</button>`;
  document.getElementById("next").onclick = () => { at += 1; showCard(); };
  document.getElementById("next").focus();
}

function finished() {
  const v = orient.visit;
  app.innerHTML = `<div class="panel">
    ${orientation()}
    <section class="done">
      <h1>That's all for today${orient.name ? ", " + esc(orient.name) : ""}.</h1>
      <p>${v ? esc(v.who) + " is visiting " + esc(v.when) + "." : "Thank you for looking through your memories."}</p>
      <button class="big secondary" id="again">Start again</button>
    </section>
    <button class="corner" id="fam">Family</button>
  </div>`;
  document.getElementById("again").onclick = panel;
  document.getElementById("fam").onclick = () => (location.hash = "#/family");
}

// =====================================================================================
// The family view: add memories and visits; see what the model estimates.
// =====================================================================================
async function family() {
  const f = await api("/api/family");
  const p = f.person;
  const g = f.groups || {};
  const chips = (list, cls) => (list || []).map((r) =>
    `<span class="chip ${cls}">${r.photo ? `<img src="/media/${esc(r.photo)}" alt="">` : ""}${esc(r.title)}</span>`).join("") || `<span class="note">None</span>`;
  app.innerHTML = `<div class="family">
    <header>
      <h1>${p.name ? esc(p.name) + "'s memories" : "Memory panel: family view"}</h1>
      <a class="btn" href="#/">Back to the panel</a>
    </header>
    <p class="note">Everything here stays on this computer. The estimates come from a simple model fitted to the panel's answers. They are not a medical assessment.</p>

    ${f.count ? `<div class="grid">
      <div class="card"><h2>This week</h2>
        <div class="stat">${f.week.familiar} of ${f.week.shown}</div>
        <div class="note">memories felt familiar when shown</div></div>
      <div class="card"><h2>Recent events vs older memories</h2>
        <div class="stat">${pct(f.recent_avg)} / ${pct(f.older_avg)}</div>
        <div class="note">estimated chance of being remembered, on average</div></div>
      <div class="card"><h2>Today's panel</h2>
        <ul class="plan">${f.plan.map((x) => `<li>${esc(x.title)} <span class="note">(${pct(x.chance)} likely)</span></li>`).join("") || "<li class='note'>Opens when the panel is first used today.</li>"}</ul></div>
    </div>
    <div class="card" style="margin-top:16px"><h2>How memory is doing over time</h2>
      ${chart(f.history)}
      <div class="legend"><span style="color:var(--accent)">model's estimate of memory change</span><span style="color:var(--accent-soft)">range it could be in (90%)</span></div>
      <p class="note">${f.estimate.settled ? "The estimate has settled enough to show a trend." : "Still uncertain: the estimate needs a few more weeks of the panel being used before it means much."}</p>
    </div>
    <div class="grid">
      <div class="card"><h2>Still strong</h2><div class="chips">${chips(g.strong, "strong")}</div></div>
      <div class="card"><h2>Starting to fade</h2><div class="chips">${chips(g.fading, "fading")}</div>
        <p class="note">Good to talk about on your next visit.</p></div>
      <div class="card"><h2>Hard to reach now</h2><div class="chips">${chips(g.hard, "hard")}</div>
        <p class="note">Mention them gently, as stories, without asking.</p></div>
    </div>` : `<div class="card" style="margin-top:16px">Add a first memory below to start.</div>`}

    <div class="grid">
      <div class="card"><h2>Add a memory</h2>
        <form id="addmem" novalidate>
          <div class="row"><label>What is it? <input name="title" placeholder="Your wedding day"></label>
            <label>Who is in it? <input name="people" placeholder="Nikos"></label></div>
          <label>A few words about it <textarea name="story" placeholder="You danced all night at the village square."></textarea></label>
          <div class="row">
            <label>Kind <select name="kind"><option value="life">An older memory</option><option value="event">A recent event</option></select></label>
            <label id="yearbox">Year <input name="year" inputmode="numeric" placeholder="1975"></label>
            <label id="datebox" hidden>Date <input name="date" type="date"></label></div>
          <div class="row">
            <label>How important to them (1-5) <input name="importance" type="number" min="1" max="5" value="3"></label>
            <label>How emotional (1-5) <input name="emotion" type="number" min="1" max="5" value="3"></label></div>
          <div class="row"><label>Photo <input name="photo" type="file" accept="image/*"></label>
            <label>Voice recorded by <input name="voice_by" placeholder="Anna"></label></div>
          <div class="row" style="align-items:center">
            <button type="button" class="btn" id="rec">Record a voice telling it</button>
            <audio id="recplay" controls hidden></audio></div>
          <div class="error" id="memerr"></div><div class="ok" id="memok"></div>
          <button class="btn go" type="submit">Add memory</button>
        </form></div>
      <div class="card"><h2>Add a visit</h2>
        <form id="addvisit" novalidate>
          <div class="row"><label>Who <input name="who" placeholder="Anna"></label>
            <label>When <input name="date" type="date"></label></div>
          <div class="error" id="viserr"></div>
          <button class="btn go" type="submit">Add visit</button>
        </form>
        <h2 style="margin-top:24px">About them</h2>
        <form id="person" novalidate>
          <div class="row"><label>Name <input name="name" value="${esc(p.name)}"></label>
            <label>Where they live <input name="place" value="${esc(p.place)}"></label></div>
          <button class="btn go" type="submit">Save</button> <span class="ok" id="perok"></span>
        </form></div>
    </div>
  </div>`;
  wireFamilyForms();
}

const pct = (x) => (x === null || x === undefined ? "-" : Math.round(x * 100) + "%");

function chart(history) {
  if (!history || history.length < 2) return `<p class="note">The chart appears after a couple of days of use.</p>`;
  const W = 640, H = 200, L = 40, B = 24;
  const xs = (i) => L + (i / (history.length - 1)) * (W - L - 10);
  const ys = (v) => H - B - v * (H - B - 10);
  const band = history.map((h, i) => `${xs(i)},${ys(h.high)}`).join(" ") + " " +
    history.map((h, i) => `${xs(history.length - 1 - i)},${ys(history[history.length - 1 - i].low)}`).join(" ");
  const line = history.map((h, i) => `${xs(i)},${ys(h.estimate)}`).join(" ");
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Model estimate over time with its uncertainty range">
    <polygon points="${band}" fill="var(--accent-soft)"/>
    <polyline points="${line}" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
    <line x1="${L}" y1="${H - B}" x2="${W - 10}" y2="${H - B}" stroke="var(--line)"/>
    <text x="${L}" y="${H - 6}">${esc(history[0].date)}</text>
    <text x="${W - 10}" y="${H - 6}" text-anchor="end">${esc(history[history.length - 1].date)}</text>
    <text x="4" y="${ys(0) - 2}">less</text><text x="4" y="${ys(0.9)}">more</text>
  </svg>`;
}

function readFile(file, maxSide = 1200) {
  // photos are shrunk before saving, so the app stays small
  return new Promise((ok) => {
    if (!file) return ok(null);
    const img = new Image(), url = URL.createObjectURL(file);
    img.onload = () => {
      const k = Math.min(1, maxSide / Math.max(img.width, img.height));
      const c = document.createElement("canvas");
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      ok(c.toDataURL("image/jpeg", 0.85));
    };
    img.onerror = () => ok(null);
    img.src = url;
  });
}

function wireFamilyForms() {
  const mem = document.getElementById("addmem");
  const kind = mem.elements.kind;
  kind.onchange = () => {
    document.getElementById("yearbox").hidden = kind.value === "event";
    document.getElementById("datebox").hidden = kind.value !== "event";
  };
  let voiceData = null, recorder = null, chunks = [];
  const rec = document.getElementById("rec");
  rec.onclick = async () => {
    if (recorder && recorder.state === "recording") { recorder.stop(); return; }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      recorder = new MediaRecorder(stream); chunks = [];
      recorder.ondataavailable = (e) => chunks.push(e.data);
      recorder.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
        const play = document.getElementById("recplay");
        play.src = URL.createObjectURL(blob); play.hidden = false;
        const r = new FileReader(); r.onload = () => (voiceData = r.result); r.readAsDataURL(blob);
        rec.textContent = "Record again";
      };
      recorder.start(); rec.textContent = "Stop recording";
    } catch { document.getElementById("memerr").textContent = "The microphone isn't available on this device."; }
  };
  for (const el of mem.elements) el.addEventListener("input", () => (document.getElementById("memerr").textContent = ""));
  mem.onsubmit = async (e) => {
    e.preventDefault();
    const err = document.getElementById("memerr");
    const v = Object.fromEntries(new FormData(mem));
    if (!v.title.trim()) return (err.textContent = "Add a few words for what the memory is.");
    if (v.kind === "life" && !/^\d{4}$/.test(v.year.trim())) return (err.textContent = "Enter the year, like 1975.");
    if (v.kind === "event" && !v.date) return (err.textContent = "Choose the date of the event.");
    const photo = await readFile(mem.elements.photo.files[0]);
    try {
      await api("/api/memory", { ...v, photo, voice: voiceData });
      family();
    } catch (x) { err.textContent = x.message; }
  };
  const vis = document.getElementById("addvisit");
  for (const el of vis.elements) el.addEventListener("input", () => (document.getElementById("viserr").textContent = ""));
  vis.onsubmit = async (e) => {
    e.preventDefault();
    const v = Object.fromEntries(new FormData(vis));
    if (!v.who.trim() || !v.date) return (document.getElementById("viserr").textContent = "Add who is visiting and when.");
    await api("/api/visit", v); family();
  };
  const per = document.getElementById("person");
  per.onsubmit = async (e) => {
    e.preventDefault();
    await api("/api/person", Object.fromEntries(new FormData(per)));
    document.getElementById("perok").textContent = "Saved.";
  };
}
