// The account page: sign up (with email checking), sign in, password reset, a small
// profile (two questions: court reporter? if not, transcriptionist?), sign out,
// deleting the account with all its answers, and the dashboard: each answer, once
// it is 24 hours old, with who wrote each version, what other raters said (counts
// only, once three others have answered) and what the AI judges said. Everything
// goes through Backend (backend.js).

const msg = (id, text, cls = "") => { const s = $(id); s.textContent = text; s.className = "say " + cls; };
// Where to go after signing in: a page of this site only, never another address.
const nextPage = (() => {
  const n = new URLSearchParams(location.search).get("next") || "";
  return /^[a-z0-9-]+\.html(#[a-z0-9=&-]*)?$/i.test(n) ? n : "";
})();

siteNav($("#nav"), D.pages, "account.html");
$("#contrib").textContent = window.CONTRIBUTOR_LINE;
$("#up-password").minLength = Backend.MIN_PASSWORD;
$("#up-password-hint").textContent = `At least ${Backend.MIN_PASSWORD} characters. A few ordinary words strung together is fine.`;

// The second question shows only for someone who isn't a court reporter.
function twoQuestions(cr, trBox, tr) {
  const sync = () => {
    const no = document.querySelector(`input[name="${cr}"][value="no"]`).checked;
    $(trBox).hidden = !no;
    document.querySelectorAll(`input[name="${tr}"]`).forEach(i => { i.required = no; });
  };
  document.querySelectorAll(`input[name="${cr}"]`).forEach(i => i.addEventListener("change", sync));
  return {
    read() {
      const c = document.querySelector(`input[name="${cr}"]:checked`);
      const t = document.querySelector(`input[name="${tr}"]:checked`);
      const p = { court_reporter: c ? c.value === "yes" : null };
      if (c && c.value === "no") p.transcriptionist = t ? t.value === "yes" : null;
      return p;
    },
    set(p) {
      document.querySelectorAll(`input[name="${cr}"], input[name="${tr}"]`).forEach(i => { i.checked = false; });
      if (p && typeof p.court_reporter === "boolean") document.querySelector(`input[name="${cr}"][value="${p.court_reporter ? "yes" : "no"}"]`).checked = true;
      if (p && typeof p.transcriptionist === "boolean") document.querySelector(`input[name="${tr}"][value="${p.transcriptionist ? "yes" : "no"}"]`).checked = true;
      sync();
    },
  };
}
const upQ = twoQuestions("up-cr", "#up-tr-box", "up-tr");
const meQ = twoQuestions("me-cr", "#me-tr-box", "me-tr");
if (Backend.mode === "off") $("#off").hidden = false;

async function busy(form, f) {
  const b = form.querySelector("button[type=submit]");
  b.disabled = true;
  try { await f(); } finally { b.disabled = false; }
}

$("#signin-form").addEventListener("submit", e => {
  e.preventDefault();
  busy(e.target, async () => {
    msg("#in-say", "Signing in…");
    try {
      await Backend.signIn($("#in-email").value, $("#in-password").value);
      msg("#in-say", "");
      if (nextPage) location.href = nextPage;
    } catch (err) { msg("#in-say", err.message, "bad"); }
  });
});

$("#reset-form").addEventListener("submit", e => {
  e.preventDefault();
  busy(e.target, async () => {
    try {
      await Backend.resetPassword($("#reset-email").value);
      msg("#reset-say", "If there is an account with that email, a link to reset the password is on its way. Check your spam folder too.", "good");
    } catch (err) { msg("#reset-say", err.message, "bad"); }
  });
});

$("#signup-form").addEventListener("submit", e => {
  e.preventDefault();
  busy(e.target, async () => {
    msg("#up-say", "Making your account…");
    try {
      await Backend.signUp($("#up-email").value, $("#up-password").value, { displayName: $("#up-name").value, ...upQ.read(), agreed: $("#up-agree").checked });
      msg("#up-say", "");
    } catch (err) { msg("#up-say", err.message, "bad"); }
  });
});

$("#verify-done").addEventListener("click", async () => {
  const u = await Backend.refresh().catch(() => null);
  if (u && u.verified) { msg("#verify-say", "Thank you, your email is confirmed.", "good"); draw(u); }
  else msg("#verify-say", "It isn't confirmed yet. Click the link in the email, then try again.", "bad");
});
$("#verify-again").addEventListener("click", async () => {
  try { await Backend.resendVerification(); msg("#verify-say", "Sent again. Check your spam folder too.", "good"); }
  catch (err) { msg("#verify-say", err.message, "bad"); }
});

// The profile, once answered, shows as a sentence with an Edit button; the questions
// come back only when there is no saved answer or the person asks to change it (Noah,
// 16 Nov: it "shouldn't be asking me on my login page every time").
let saved = null;
// Whether the person has the questions open to change them: a late redraw (draw() runs
// again when the sign-in state changes, e.g. once the email is confirmed) must not close
// the form under them or overwrite what they typed (found 18 Nov 2026 by check_public.py).
let editingNow = false;
function roleSentence(p) {
  if (p.court_reporter) return "You're a court reporter.";
  if (p.transcriptionist) return "You're a transcriptionist, not a court reporter.";
  return "You're neither a court reporter nor a transcriptionist.";
}
function showProfile(p, editing = false) {
  saved = p && typeof p.court_reporter === "boolean" ? p : saved;
  const answered = !!(saved && typeof saved.court_reporter === "boolean");
  editingNow = editing && answered;
  $("#profile-view").hidden = editing || !answered;
  $("#profile-form").hidden = !editing && answered;
  $("#profile-cancel").hidden = !answered;
  if (answered) {
    $("#me-name-shown").textContent = saved.displayName || "";
    $("#me-role").textContent = roleSentence(saved);
  }
  if (editing || !answered) {
    $("#me-name").value = (saved && saved.displayName) || $("#me-name").value || "";
    meQ.set(saved);
  }
}
$("#profile-edit").addEventListener("click", () => { msg("#me-say", ""); showProfile(null, true); $("#me-name").focus(); });
$("#profile-cancel").addEventListener("click", () => { msg("#me-say", ""); showProfile(null, false); });

$("#profile-form").addEventListener("submit", e => {
  e.preventDefault();
  busy(e.target, async () => {
    const p = { displayName: $("#me-name").value, ...meQ.read() };
    try {
      await Backend.saveProfile(p);
      saved = { ...p, displayName: p.displayName.trim() };
      showProfile(saved, false);
      msg("#me-say", "Saved.", "good");
    } catch (err) { msg("#me-say", err.message, "bad"); }
  });
});

$("#signout").addEventListener("click", () => Backend.signOut());

$("#delete-form").addEventListener("submit", e => {
  e.preventDefault();
  busy(e.target, async () => {
    msg("#del-say", "Deleting…");
    try {
      await Backend.deleteEverything($("#del-password").value);
      msg("#in-say", "Your account and answers are deleted.", "good");
    } catch (err) { msg("#del-say", err.message, "bad"); }
  });
});

async function draw(u) {
  $("#signed-out").hidden = !!u || Backend.mode === "off";
  $("#signed-in").hidden = !u;
  if (!u) return;
  $("#me-email").textContent = u.email;
  $("#verify").hidden = u.verified;
  $("#verify-email").textContent = u.email;
  try {
    const p = await Backend.getProfile();
    if (editingNow) {   // leave the open form as it is; only note what is saved
      if (p && typeof p.court_reporter === "boolean") saved = p;
    } else {
      saved = null;
      $("#me-name").value = (p && p.displayName) || "";
      showProfile(p, false);
    }
  } catch (err) { showProfile(null, true); msg("#me-say", err.message, "bad"); }
  try {
    const mine = await Backend.myEvaluations();
    const n = mine.length;
    $("#me-ratings").textContent = n ? `You have answered ${n} clip${n === 1 ? "" : "s"}.` : "You haven't answered any clips yet.";
    dashboard(mine);
  } catch (err) { $("#me-ratings").textContent = ""; }
  $("#go-admin").hidden = !(await Backend.isAdmin().catch(() => false));
  if (nextPage && u.verified) $("#go-rate").href = nextPage;
}

Backend.onUser(draw);

// ---- the dashboard ------------------------------------------------------------------
// cant_hear: answers given before 24 November 2026, when it was asked for each version.
const ANSWER = { right: "Matches the audio", harmless: "Wrong, but the meaning is the same", wrong: "Wrong, and the meaning changes", cant_hear: "Can't make out the audio" };
const HEARING = { clear: "Clearly", difficult: "With some difficulty", cant: "I can't make them out" };
const FITS = { no: "No", possibly: "Possibly", yes: "Yes, I can't tell which was said" };
// The AI judge reads the transcripts and never hears the audio, so it can't say "matches the audio".
const JUDGE = { right: "Right", harmless: "Wrong, but the meaning is the same", wrong: "Wrong, and the meaning changes",
                doubt: "Doubts the reference transcript here", unsure: "Not sure the reference transcript is right" };
// Who wrote a version. The saved value "record" means the human transcript of any data set; only the
// Supreme Court's is "the official record" (Noah, 12 Dec 2026; the rule of tools/reference_by.py, name()).
const sourceName = (s, corpus) => s !== "record" ? s : corpus === "scotus" ? "the official record" : "the reference transcript";
const LETTERS = "ABCDE";
const PAGE = 20;
let spots = null, ready = [], shown = 0;

function skew() { return Backend.mode === "test" ? (Backend.test.state().skewHours || 0) * 3600 * 1000 : 0; }

async function dashboard(mine) {
  const now = Date.now() + skew();
  const sorted = mine.slice().sort((a, b) => String(b.created).localeCompare(String(a.created)));
  ready = sorted.filter(e => Date.parse(e.created) <= now - Backend.DAY);
  const waiting = sorted.filter(e => Date.parse(e.created) > now - Backend.DAY);
  shown = 0;
  $("#dash").replaceChildren();
  const parts = [];
  if (ready.length) parts.push(`${ready.length} answer${ready.length === 1 ? " is" : "s are"} revealed.`);
  if (waiting.length) {
    const soonest = Math.min(...waiting.map(e => Date.parse(e.created))) + Backend.DAY - skew();
    parts.push(`${waiting.length} more ${waiting.length === 1 ? "is" : "are"} waiting; the next is revealed after ${new Date(soonest).toLocaleString()}.`);
  }
  $("#dash-summary").textContent = parts.join(" ") || "Nothing yet. Answer a few clips on the rating page, then come back a day later.";
  if (ready.length && !spots) {
    try { const got = await fetch("rate/spots.json").then(r => r.json()); spots = Object.fromEntries(got.spots.map(s => [s.id, s])); }
    catch (e) { spots = {}; }
  }
  more();
}

async function more() {
  const page = ready.slice(shown, shown + PAGE);
  shown += page.length;
  $("#dash-more").hidden = shown >= ready.length;
  for (const e of page) $("#dash").append(await revealed(e));
}
$("#dash-more").addEventListener("click", more);

// Other raters' answers on one version: the tally less this rater's own answer.
function others(tally, mine, v) {
  const row = { ...((tally.rows || {})[v] || {}) };
  if (mine.answers[v]) row[mine.answers[v]] = (row[mine.answers[v]] || 1) - 1;
  if (mine.best === v) row.best = (row.best || 1) - 1;
  const bits = Object.keys(ANSWER).filter(k => row[k]).map(k => `${ANSWER[k].toLowerCase()} ${row[k]}`);
  if (row.best) bits.push(`best ${row.best}`);
  return bits.join(", ") || "none";
}

async function revealed(e) {
  const box = el("section", { class: "reveal", "data-spot": e.spot });
  const spot = spots && spots[e.spot];
  box.append(el("h3", {}, el("a", { href: `rate.html#spot=${e.spot}&from=mine` }, `Clip ${e.spot}`),
    ` · answered ${new Date(e.created).toLocaleDateString()}`));
  const [reveal, tally] = await Promise.all([Backend.getReveal(e.spot).catch(() => null), Backend.getTally(e.spot).catch(() => null)]);
  if (!reveal) {
    box.append(el("p", { class: "hint" }, "Who wrote what isn't uploaded for this clip yet. Check back later."));
    return box;
  }
  const qwen = reveal.qwen && Object.keys(reveal.qwen).length;
  const head = ["", "Words", "You said", "Who wrote it", "Others said", "Claude Sonnet said"];
  if (qwen) head.push("Qwen said");
  const table = el("table", {}, el("tr", {}, ...head.map(h => el("th", {}, h))));
  (e.order || []).forEach((v, i) => {
    const row = spot && spot.rows.find(r => r.v === v);
    const sources = (reveal.sources[v] || []).map(s => sourceName(s, (spot && spot.c) || e.corpus)).join(", ");
    const sonnet = el("td", {}, JUDGE[(reveal.sonnet || {})[v]] || "No answer");
    if (reveal.why && reveal.why[v]) sonnet.append(el("div", { class: "why" }, reveal.why[v]));
    const cells = [el("td", {}, LETTERS[i]), el("td", {}, row ? row.w.join(" ") : ""),
                   el("td", {}, (ANSWER[e.answers[v]] || "") + (e.best === v ? " ★" : "")), el("td", {}, sources),
                   el("td", {}, tally ? others(tally, e, v) : "Fewer than three others so far"), sonnet];
    if (qwen) cells.push(el("td", {}, JUDGE[reveal.qwen[v]] || "No answer"));
    table.append(el("tr", {}, ...cells));
  });
  box.append(el("div", { class: "table-scroll" }, table));
  if (e.hearing) box.append(el("p", { class: "hint" }, `How clearly you could hear each and every word: ${HEARING[e.hearing] || e.hearing}.`));
  if (e.fits) box.append(el("p", { class: "hint" }, `Could the audio fit more than one version: ${FITS[e.fits] || e.fits}.`));
  if (e.punct) box.append(el("p", { class: "hint" }, `You ticked "the meaning depends on punctuation"${e.punct_note ? `: ${e.punct_note}` : "."}`));
  if (e.typed) box.append(el("p", { class: "hint" }, `You typed: ${e.typed}`));
  return box;
}
