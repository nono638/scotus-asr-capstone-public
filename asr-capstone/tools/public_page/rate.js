// The rating page (hosting/EVALUATION-DESIGN.md): one spot at a time, a few seconds
// of audio where transcripts disagree. Every version is shown blind, lower case and
// without punctuation, in an order shuffled for each rater. First: how clearly can the
// words be heard; after the versions: could the audio fit more than one. Each version gets
// one of three answers, one may get the "best" star, and there is a punctuation tick and a
// box to type what was said. Nothing is revealed on saving: who wrote what, what
// other raters said and what the AI judges said appear on the account page 24 hours
// later (the database rules enforce the wait).
//
// rate/spots.json (tools/build_spots.py, then tools/build_public.py):
//   {spots: [{id, c, clip, views: [{key, label, from, to}], rows: [{v, w: [words], u: [0/1]}]}],
//    targeted: [ids, best first], ordinary: [ids], checks: [ids]}

const NAMES = { scotus: "Supreme Court", edacc: "EdAcc", coraal: "CORAAL" };
// The three answers, worded with Noah (24 November 2026; before, four, the fourth "Can't make
// out the audio", which is now asked once for the clip). The stored keys have not changed.
const ANSWER_TEXT = [
  ["right", "Matches the audio"],
  ["harmless", "Wrong, but the meaning is the same"],
  ["wrong", "Wrong, and the meaning changes"],
];
const LETTERS = "ABCDE";
// Of every ten spots offered: about eight targeted, one ordinary, one check.
const SHARE_ORDINARY = 0.1, SHARE_CHECK = 0.1;
// A targeted spot is offered until it has this many raters, those under FEW first.
const ENOUGH = 5, FEW = 3;

let data = null, byId = {}, poolOf = {};
let user = null, mine = new Map(), coverage = {}, open = false;
// The research agreement (22 Nov 2026): nothing is saved until the person has ticked it.
let profile = null;
const agreed = () => !!(profile && profile.agreed === Backend.AGREEMENT.version);
const mustAgree = () => !!(user && user.verified && Backend.mode !== "off" && !agreed());
let current = null, order = [], played = new Set(), cameFrom = "targeted", shownAt = Date.now(), locked = false, shownId = null;

$("#contrib").textContent = window.CONTRIBUTOR_LINE;
// Clips skipped in this visit: not offered again until nothing else is left.
const skipped = new Set();
let saving = false, loads = 0;
$("#skip").addEventListener("click", () => { if (saving) return; if (current) skipped.add(current.id); next(); });
// Enter in a one-line box must not save the clip and move on.
$("#questions").addEventListener("keydown", e => { if (e.key === "Enter" && e.target.matches("input[type=text]")) e.preventDefault(); });
// The optional one-of-several answers can be taken off again with a second click.
document.querySelectorAll('#difference input, #interest input').forEach(input => {
  input.addEventListener("click", () => {
    if (input.dataset.was === "1") { input.checked = false; input.dataset.was = ""; }
    else { document.querySelectorAll(`input[name="${input.name}"]`).forEach(o => { o.dataset.was = ""; }); input.dataset.was = "1"; }
  });
});

function say(text, cls = "") { const s = $("#say"); s.textContent = text; s.className = "say " + cls; }

// A small seeded shuffle, so a rater sees the same order when they come back.
function seeded(text) {
  let h = 2166136261;
  for (const ch of text) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
  return () => { h = (Math.imul(h ^ (h >>> 15), 2246822507) + 0x9e3779b9) >>> 0; return h / 4294967296; };
}
function shuffled(list, seed) {
  const rand = seeded(seed), out = list.slice();
  for (let i = out.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [out[i], out[j]] = [out[j], out[i]]; }
  return out;
}

// ---- which spot next ------------------------------------------------------------
function fresh(id) { return byId[id] && !mine.has(id) && !skipped.has(id) && (!current || id !== current.id); }
function pickTargeted() {
  const left = data.targeted.filter(id => fresh(id) && (coverage[id] || 0) < ENOUGH);
  return left.find(id => (coverage[id] || 0) < FEW) || left[0];
}
function pickFrom(list) {
  const left = list.filter(fresh);
  return left.length ? left[Math.floor(Math.random() * left.length)] : undefined;
}
function next() {
  if (!data) return;
  const roll = Math.random();
  let pick, from = "targeted";
  if (roll < SHARE_CHECK) { pick = pickFrom(data.checks); from = "check"; }
  else if (roll < SHARE_CHECK + SHARE_ORDINARY) { pick = pickFrom(data.ordinary); from = "ordinary"; }
  if (!pick) { pick = pickTargeted(); from = "targeted"; }
  if (!pick) { pick = pickFrom(data.ordinary); from = "ordinary"; }
  if (!pick) { pick = pickFrom(data.checks); from = "check"; }
  if (!pick && skipped.size) { skipped.clear(); return next(); }      // only skipped clips are left: offer them again
  const left = data.spots.filter(s => !mine.has(s.id)).length;
  $("#queue-note").textContent = `${left.toLocaleString()} clips you haven't answered.`;
  if (!pick) {
    current = null;
    $("#questions").hidden = true;
    $("#spot").replaceChildren(el("p", { class: "notice" }, "You have answered every clip. Thank you!"));
    return;
  }
  show(pick, from);
  history.replaceState(null, "", `#spot=${pick}&from=queue`);
}

// ---- one spot -----------------------------------------------------------------------
function show(id, from) {
  const s = byId[id];
  say("");
  if (!s) {
    current = null;
    $("#questions").hidden = true;
    $("#spot").replaceChildren(el("p", { class: "notice" }, `Clip ${id} isn't on the rating page.`));
    return;
  }
  // Drawn again for the same spot (after signing in, say): keep what was played.
  if (shownId !== id) { played = new Set(); shownAt = Date.now(); shownId = id; }
  current = s;
  cameFrom = from;
  const saved = mine.get(id);
  // The order: as first shown to this rater, or shuffled for them.
  const ids = s.rows.map(r => r.v);
  order = saved && saved.order && saved.order.every(v => ids.includes(v)) && saved.order.length === ids.length
    ? saved.order.slice() : shuffled(ids, (user ? user.uid : "visitor") + "|" + id);

  const card = el("article", { class: "failure-card" });
  card.append(el("p", { class: "card-kind" }, `${NAMES[s.c]} · clip ${id}`),
    el("h3", {}, "What do you hear?"));
  const player = Listen.create(card, { clip: s.clip, views: s.views, view: "short",
    onPlayed: key => { if (key === "short" || key === "long") played.add(key); } });
  card.append(player.controls("Play"));
  $("#spot").replaceChildren(card);

  const box = $("#versions");
  box.replaceChildren();
  order.forEach((v, i) => {
    const row = s.rows.find(r => r.v === v);
    const words = el("p", { class: "version-words" });
    row.w.forEach((w, k) => {
      if (k) words.append(" ");
      words.append(row.u[k] ? el("u", {}, w) : w);
    });
    if (!row.w.length) words.append(el("i", {}, "(nothing written here)"));
    const choices = el("div", { class: "version-choices", role: "radiogroup", "aria-label": `Version ${LETTERS[i]}` });
    ANSWER_TEXT.forEach(([key, label]) => {
      const input = el("input", { type: "radio", name: `ans-${v}`, value: key, "data-v": v });
      choices.append(el("label", { class: "pill" }, input, el("span", {}, label)));
    });
    const best = el("label", { class: "pill best" }, el("input", { type: "radio", name: "best", value: v }), el("span", {}, "☆ Best"));
    choices.append(best);
    box.append(el("div", { class: "version", "data-v": v }, el("span", { class: "version-letter" }, LETTERS[i]), words, choices));
  });
  // The star can be taken off again: a second click on a starred row clears it.
  box.querySelectorAll('input[name="best"]').forEach(input => {
    input.addEventListener("click", () => {
      if (input.dataset.was === "1") { input.checked = false; input.dataset.was = ""; }
      else { box.querySelectorAll('input[name="best"]').forEach(o => { o.dataset.was = ""; }); input.dataset.was = "1"; }
    });
  });

  $("#typed-hint").textContent = s.c === "coraal"
    ? "Type what you hear. CORAAL bleeps names and places: leave those out, and don't try to fill them in."
    : "Type what you hear.";
  $("#questions").hidden = false;
  fill(saved);
}

// A visitor who answers before signing in keeps their answers: they are held in this
// tab's sessionStorage (never sent anywhere) and put back when the clip is shown again.
const DRAFT = id => `rate-draft-${id}`;
function keepDraft() {
  if (!current || locked || mine.has(current.id)) return;
  try { sessionStorage.setItem(DRAFT(current.id), JSON.stringify(answer())); } catch (e) { /* storage off: nothing kept */ }
}
function takeDraft(id) {
  try { const d = JSON.parse(sessionStorage.getItem(DRAFT(id)) || "null"); return d && typeof d === "object" ? d : null; } catch (e) { return null; }
}
function dropDraft(id) { try { sessionStorage.removeItem(DRAFT(id)); } catch (e) { /* nothing to drop */ } }
function setExtras(r) {
  const pick = (name, value) => { const i = $(`#questions input[name="${name}"][value="${value}"]`); if (i) { i.checked = true; i.dataset.was = "1"; } };
  if (r && r.difference) pick("difference", r.difference);
  if (r && r.interest) pick("interest", r.interest);
  $("#comment").value = r && r.comment ? r.comment : "";
  if (r && r.hearing) pick("hearing", r.hearing);
  // An answer given when this was a tick (23 November) counts as "yes".
  if (r && (r.fits || r.ambiguous)) pick("fits", r.fits || "yes");
  cantNote();
}
// Someone who can't make the words out may save without judging the versions.
function picked(name) { const i = $(`#questions input[name="${name}"]:checked`); return i ? i.value : ""; }
function cantNote() { $("#cant-note").hidden = picked("hearing") !== "cant"; }
$("#hearing").addEventListener("change", cantNote);
$("#questions").addEventListener("change", keepDraft);
$("#questions").addEventListener("input", keepDraft);
$("#questions").addEventListener("click", () => setTimeout(keepDraft));

function fill(r) {
  $("#questions").querySelectorAll("input[type=radio], input[type=checkbox]").forEach(i => { i.checked = false; i.dataset.was = ""; });
  const draft = r ? null : takeDraft(current.id);
  if (draft) {
    Object.entries(draft.answers || {}).forEach(([v, a]) => { const i = $(`#versions input[name="ans-${v}"][value="${a}"]`); if (i) i.checked = true; });
    if (draft.best) { const b = $(`#versions input[name="best"][value="${draft.best}"]`); if (b) { b.checked = true; b.dataset.was = "1"; } }
    $("#punct").checked = !!draft.punct;
    $("#punct-note").value = draft.punct_note || "";
    $("#typed").value = draft.typed || "";
    setExtras(draft);
    locked = false;
    $("#questions").querySelectorAll("input, textarea").forEach(i => { i.disabled = false; });
    $("#save").disabled = $("#save-next").disabled = false;
    $("#save-next").textContent = "Save and next";
    if (user && Object.keys(draft.answers || {}).length) say("Your unsaved answers for this clip are filled in. Press Save to keep them.");
    return;
  }
  $("#punct-note").value = r ? r.punct_note : "";
  $("#typed").value = r ? r.typed : "";
  setExtras(r);
  locked = false;
  if (r) {
    Object.entries(r.answers || {}).forEach(([v, a]) => { const i = $(`#versions input[name="ans-${v}"][value="${a}"]`); if (i) i.checked = true; });
    if (r.best) { const b = $(`#versions input[name="best"][value="${r.best}"]`); if (b) { b.checked = true; b.dataset.was = "1"; } }
    $("#punct").checked = !!r.punct;
    const created = Date.parse(r.created);
    locked = created <= Date.now() + skew() - Backend.DAY;
    const when = new Date(created).toLocaleString();
    if (locked) say(`You answered this clip on ${when}. It is locked now; who wrote what is on your account page.`);
    else say(`You answered this clip on ${when}. You can change it until ${new Date(created + Backend.DAY).toLocaleString()}.`);
  }
  $("#questions").querySelectorAll("input, textarea").forEach(i => { i.disabled = locked; });
  $("#save").disabled = $("#save-next").disabled = locked;
  $("#save-next").textContent = "Save and next";
}
// Test mode's "pretend 25 hours have passed" moves the clock forward.
function skew() { return Backend.mode === "test" ? (Backend.test.state().skewHours || 0) * 3600 * 1000 : 0; }

function answer() {
  const answers = {};
  order.forEach(v => { const i = $(`#versions input[name="ans-${v}"]:checked`); if (i) answers[v] = i.value; });
  const best = $('#versions input[name="best"]:checked');
  const before = mine.get(current.id);
  const seconds = Math.min(86400, Math.round((Date.now() - shownAt) / 1000) + (before ? before.seconds || 0 : 0));
  const difference = $('#difference input:checked'), interest = $('#interest input:checked');
  // What was played when the answer was first given is kept when it is edited later.
  const everPlayed = [...new Set([...(before && before.played || []), ...played])].slice(0, 2);
  return {
    difference: difference ? difference.value : "", interest: interest ? Number(interest.value) : 0,
    comment: $("#comment").value.trim(), hearing: picked("hearing"), fits: picked("fits"),
    order: order.slice(), answers, best: best ? best.value : "",
    punct: $("#punct").checked, punct_note: $("#punct-note").value.trim(), typed: $("#typed").value.trim(),
    played: everPlayed, seconds, came_from: before ? before.came_from : cameFrom,
  };
}

async function save(goOn) {
  if (!current || locked) return;
  const a = answer();
  const missing = order.filter(v => !a.answers[v]).map(v => LETTERS[order.indexOf(v)]);
  if (!a.hearing) return say("Please say how clearly you can hear the words (the question above the versions).", "bad");
  if (missing.length && a.hearing !== "cant") return say(`Please choose an answer for ${missing.join(", ")}.`, "bad");
  if (!a.fits && a.hearing !== "cant") return say("Please say whether the audio could fit more than one version.", "bad");
  if (!user) { keepDraft(); return say("Please sign in to save. Your answers are kept in this tab and will be filled in again after you sign in.", "bad"); }
  if (mustAgree()) {
    $("#agree").scrollIntoView({ block: "center" });
    return say("Not saved yet: please tick the research agreement at the top of the page, then save again. Your answers here are kept.", "bad");
  }
  const s = current;
  saving = true;
  $("#save").disabled = $("#save-next").disabled = $("#skip").disabled = true;
  say("Saving…");
  try {
    const got = await Backend.saveEvaluation(s.id, s.c, a);
    const before = mine.get(s.id);
    mine.set(s.id, { ...a, spot: s.id, corpus: s.c, created: before ? before.created : got.at, updated: new Date().toISOString() });
    dropDraft(s.id);
    shownAt = Date.now();
    drawMine();
    say(got.created ? "Saved. Thank you! What others said shows on your account page in 24 hours." : "Your changes are saved.", "good");
    if (goOn && current === s) next();
  } catch (e) {
    say(e.message, "bad");
  } finally {
    saving = false;
    $("#skip").disabled = false;
    if (!locked) $("#save").disabled = $("#save-next").disabled = false;
  }
}
$("#questions").addEventListener("submit", e => { e.preventDefault(); save(true); });
$("#save").addEventListener("click", () => save(false));

// ---- who is here ------------------------------------------------------------------
function drawMine() {
  const ul = $("#mine");
  const rows = [...mine.values()].sort((a, b) => String(b.updated).localeCompare(String(a.updated)));
  ul.replaceChildren(...rows.map(r => el("li", {},
    el("a", { href: `#spot=${r.spot}&from=mine` }, `Clip ${r.spot}`),
    ` · ${NAMES[r.corpus] || ""} · ${new Date(r.created || r.updated).toLocaleDateString()}`)));
  if (!rows.length) ul.append(el("li", {}, user ? "None yet." : "Sign in to see the clips you have answered."));
}

function drawWho() {
  const note = $("#who-note"), gate = $("#gate"), link = $("#signin-to-save");
  const here = encodeURIComponent("rate.html" + location.hash);
  note.hidden = false;
  link.hidden = true;
  if (Backend.mode === "off") {
    note.textContent = "Accounts are not switched on yet, so answers can't be saved. You can still listen.";
  } else if (!user) {
    note.replaceChildren("You can listen without an account. To save answers, ", el("a", { href: `account.html?next=${here}` }, "sign in or make an account"), ".");
    link.hidden = false;
    link.href = `account.html?next=${here}`;
    link.textContent = "Sign in to save";
  } else if (!user.verified) {
    note.replaceChildren("Please confirm your email address before saving: use the link in the email we sent. ", el("a", { href: "account.html" }, "Your account"), ".");
  } else {
    note.hidden = true;
  }
  $("#agree").hidden = !mustAgree();
  if (Backend.contactEmail) $("#agree-contact").replaceChildren(el("a", { href: "mailto:" + Backend.contactEmail }, Backend.contactEmail));
  gate.hidden = open || Backend.mode === "off";
  gate.textContent = "Saving answers is open only to invited testers until CUNY's research office has reviewed the study. If you are not one, your answers won't be saved yet; you can still listen and look around.";
}

$("#agree-go").addEventListener("click", async () => {
  const note = $("#agree-say");
  if (!$("#agree-tick").checked) { note.textContent = "Please tick the box first."; note.className = "say bad"; return; }
  $("#agree-go").disabled = true;
  try {
    await Backend.agree();
    profile = await Backend.getProfile();
    note.textContent = "";
    drawWho();
    say("Thank you. You can save your answers now.", "good");
  } catch (e) { note.textContent = e.message; note.className = "say bad"; }
  $("#agree-go").disabled = false;
});

function route() {
  const m = location.hash.match(/spot=([a-z0-9]+)(?:&from=([a-z]+))?/);
  if (!m) return next();
  if (current && current.id === m[1]) return;
  // A reload on a clip the queue offered, since answered: move on to one not yet answered.
  if (m[2] === "queue" && mine.has(m[1])) return next();
  show(m[1], m[2] === "mine" ? "mine" : poolOf[m[1]] && m[2] !== "link" ? poolOf[m[1]] : "link");
}

siteNav($("#nav"), D.pages, "rate.html");
fetch("rate/spots.json").then(r => { if (!r.ok) throw new Error("the list of clips answered " + r.status); return r.json(); }).then(got => {
  data = got;
  byId = Object.fromEntries(got.spots.map(s => [s.id, s]));
  got.targeted.forEach(id => { poolOf[id] = "targeted"; });
  got.ordinary.forEach(id => { poolOf[id] = "ordinary"; });
  got.checks.forEach(id => { poolOf[id] = "check"; });
  route();
  addEventListener("hashchange", route);
  drawMine();
}).catch(e => { $("#spot").textContent = `The clips didn't load (${e.message}).`; });

Backend.onUser(async u => {
  // Two sign-in changes close together: only the latest one's answers are kept.
  const load = ++loads;
  let isOpen = false, got = new Map(), seen = {}, failed = "", prof = null;
  isOpen = await Backend.isOpen().catch(() => false);
  if (u) {
    prof = await Backend.getProfile().catch(() => null);
    for (let tries = 0; tries < 2; tries++) {
      try { (await Backend.myEvaluations()).forEach(r => got.set(r.spot, r)); failed = ""; break; } catch (e) { failed = e.message; }
    }
    try { seen = await Backend.coverage(); } catch (e) { seen = {}; }
  }
  if (load !== loads) return;
  user = u; mine = got; coverage = seen; open = isOpen; profile = prof;
  drawWho();
  drawMine();
  if (current && data) {
    const id = current.id, queued = /from=queue/.test(location.hash);
    current = null;
    // The clip on screen was offered by the queue and turns out to be answered already.
    if (queued && mine.has(id)) next(); else show(id, cameFrom);
  }
  if (failed) say("Your earlier answers didn't load (" + failed + "), so a clip you have answered may come up again. Reloading the page usually fixes it.", "bad");
});
