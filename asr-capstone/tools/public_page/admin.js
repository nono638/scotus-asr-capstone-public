// The admin page: every answer as a CSV (for tools/read_ratings.py), uploading the
// reveals, publishing the tallies, and the hidden "verified by Noah" mark. Only
// someone whose uid is in config/access.admins can do any of it
// (hosting/firestore.rules), so the page just tries, and says so if it may not.
// Nothing is read until a button is pressed (hosting/AUTH-REVIEW.md, risk 5).

// The columns, in order. No email or display name: the uid links one person's answers.
// "mine" is true on the rows of whoever is signed in and pressed the button (an admin), so the
// file says which rater is the admin without naming anyone else (added 11 Dec 2026).
let me = null;
Backend.onUser(u => { me = u; });
const POSITIONS = [1, 2, 3, 4, 5];
const COLUMNS = ["evaluation_id", "uid", "spot", "corpus", "licence", "guidelines", "came_from", "order",
                 ...POSITIONS.flatMap(n => [`shown_${n}`, `answer_${n}`]), "best", "answers_json",
                 "punct", "punct_note", "typed", "played", "seconds", "difference", "interest", "comment", "hearing", "fits", "ambiguous", "created", "updated",
                 "court_reporter", "transcriptionist", "verified", "mine"];

function csvCell(v) {
  let s = Array.isArray(v) ? v.join(";") : v === null || v === undefined ? "" : String(v);
  // A cell starting with = + - @ would run as a formula in a spreadsheet; read_ratings.py takes the ' off.
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}
// One row per answer: the versions in the order the rater saw them, with their answer.
function flat(e, profiles, verified) {
  const p = profiles[e.uid] || {};
  const row = { ...e, evaluation_id: e.id, answers_json: JSON.stringify(e.answers || {}),
                court_reporter: p.court_reporter, transcriptionist: p.transcriptionist,
                verified: verified[e.uid] && verified[e.uid].verified ? true : "",
                mine: me && e.uid === me.uid ? true : "" };
  POSITIONS.forEach(n => {
    const v = (e.order || [])[n - 1] || "";
    row[`shown_${n}`] = v;
    row[`answer_${n}`] = v ? (e.answers || {})[v] || "" : "";
  });
  return row;
}
function toCsv(rows) {
  const lines = [COLUMNS.join(",")];
  rows.forEach(r => lines.push(COLUMNS.map(c => csvCell(r[c])).join(",")));
  return lines.join("\r\n") + "\r\n";
}
function download(name, text) {
  const a = el("a", { href: URL.createObjectURL(new Blob([text], { type: "text/csv" })), download: name });
  document.body.append(a); a.click(); a.remove();
}
const say = (id, text, cls = "") => { const s = $(id); s.textContent = text; s.className = "say " + cls; };

const SLUG = { "CC BY 4.0": "scotus", "CC BY-SA 4.0": "edacc", "CC BY-NC-SA 4.0": "coraal" };
document.querySelectorAll("#admin button[data-licence]").forEach(b => b.addEventListener("click", async () => {
  const licence = b.dataset.licence;
  say("#say", "Reading every answer…");
  try {
    const [evals, people, verified] = await Promise.all([Backend.allEvaluations(), Backend.allProfiles(), Backend.listVerified()]);
    const profiles = Object.fromEntries(people.map(p => [p.uid, p]));
    const rows = (licence ? evals.filter(r => r.licence === licence) : evals).map(e => flat(e, profiles, verified));
    const name = `answers-${licence ? SLUG[licence] : "all"}-${new Date().toISOString().slice(0, 10)}.csv`;
    download(name, toCsv(rows));
    const raters = new Set(rows.map(r => r.uid)).size;
    const mine = rows.filter(r => r.mine === true).length;
    say("#say", `${rows.length} answer${rows.length === 1 ? "" : "s"} from ${raters} ${raters === 1 ? "person" : "people"} in ${name}; ${mine} of them yours (the "mine" column).`, "good");
  } catch (e) { say("#say", e.message, "bad"); }
}));

$("#reveals-go").addEventListener("click", async () => {
  const f = $("#reveals-file").files[0];
  if (!f) return say("#reveals-say", "Choose transcript-sources.json first.", "bad");
  try {
    const obj = JSON.parse(await f.text());
    const ids = Object.keys(obj);
    if (!ids.length || !ids.every(id => /^s[0-9a-f]{9}$/.test(id))) return say("#reveals-say", "That isn't a transcript-sources.json from tools/build_spots.py.", "bad");
    say("#reveals-say", `Uploading ${ids.length} spots…`);
    const n = await Backend.uploadReveals(obj, done => say("#reveals-say", `Uploaded ${done} of ${ids.length}…`));
    say("#reveals-say", `Uploaded ${n} spots.`, "good");
  } catch (e) { say("#reveals-say", e.message, "bad"); }
});

$("#tallies-go").addEventListener("click", async () => {
  say("#tallies-say", "Reading every answer and writing the counts…");
  try {
    const got = await Backend.publishTallies();
    say("#tallies-say", `${got.spots} spot${got.spots === 1 ? " has" : "s have"} answers; ${got.tallies} ha${got.tallies === 1 ? "s" : "ve"} four or more, so their tallies are published.`, "good");
  } catch (e) { say("#tallies-say", e.message, "bad"); }
});

async function drawPeople() {
  say("#people-say", "Loading…");
  try {
    const [people, verified] = await Promise.all([Backend.allProfiles(), Backend.listVerified()]);
    const table = el("table", { class: "admin-table" },
      el("tr", {}, ...["User id", "Display name", "Court reporter", "Transcriptionist", "Verified", "Note", ""].map(h => el("th", {}, h))));
    const yn = v => v === true ? "yes" : v === false ? "no" : "";
    people.forEach(p => {
      const mark = verified[p.uid] || {};
      const tick = el("input", { type: "checkbox", "aria-label": `Verified: ${p.displayName}` });
      tick.checked = !!mark.verified;
      const note = el("input", { type: "text", maxlength: "200", "aria-label": `Note: ${p.displayName}` });
      note.value = mark.note || "";
      const save = el("button", { type: "button", class: "btn" }, "Save");
      save.addEventListener("click", async () => {
        try { await Backend.setVerified(p.uid, tick.checked, note.value); say("#people-say", `Saved for ${p.displayName}.`, "good"); }
        catch (e) { say("#people-say", e.message, "bad"); }
      });
      table.append(el("tr", {}, el("td", {}, el("code", {}, p.uid)), el("td", {}, p.displayName || ""),
        el("td", {}, yn(p.court_reporter)), el("td", {}, yn(p.transcriptionist)), el("td", {}, tick), el("td", {}, note), el("td", {}, save)));
    });
    $("#people").replaceChildren(table);
    say("#people-say", `${people.length} rater${people.length === 1 ? "" : "s"}.`);
  } catch (e) { say("#people-say", e.message, "bad"); }
}
$("#people-go").addEventListener("click", drawPeople);

// ---- the dashboard: accounts, when they joined, and how much each has rated -------
// "Joined" is the profile's `created`, saved at sign-up since the rules allowed it
// (backend.js SAVE_JOINED); older accounts have none, so they show the day they were
// first seen (their first answer or first profile save) instead, marked as such.
const DATASET = { scotus: "Supreme Court", edacc: "EdAcc", coraal: "CORAAL" };
const day = iso => (iso || "").slice(0, 10);
async function drawDashboard() {
  say("#dash-say", "Reading every profile and every answer…");
  try {
    const [people, evals, verified] = await Promise.all([Backend.allProfiles(), Backend.allEvaluations(), Backend.listVerified()]);
    const by = {};
    evals.forEach(e => (by[e.uid] = by[e.uid] || []).push(e));
    const rows = people.map(p => {
      const mine = (by[p.uid] || []).sort((a, b) => String(a.created).localeCompare(String(b.created)));
      const firstSeen = [mine[0] && mine[0].created, p.updated].filter(Boolean).sort()[0] || "";
      const count = c => mine.filter(e => e.corpus === c).length;
      return { name: p.displayName || "", uid: p.uid, joined: p.created ? day(p.created) : "", firstSeen: day(firstSeen),
               first: day(mine[0] && mine[0].created), last: day(mine.length ? mine[mine.length - 1].created : ""),
               n: mine.length, scotus: count("scotus"), edacc: count("edacc"), coraal: count("coraal"),
               agreed: p.agreed ? `${day(p.agreed_at)} (v${p.agreed})` : "",
               reporter: p.court_reporter === true ? "court reporter" : p.transcriptionist === true ? "transcriptionist" : "",
               verified: verified[p.uid] && verified[p.uid].verified ? "yes" : "" };
    }).sort((a, b) => b.n - a.n || (a.joined || a.firstSeen).localeCompare(b.joined || b.firstSeen));
    // Answers from accounts whose profile is gone (deleted) still count in the totals.
    const week = Date.now() - 7 * 24 * 3600 * 1000;
    const tiles = [["Accounts", people.length], ["Have rated a clip", rows.filter(r => r.n).length],
                   ["Clips rated", evals.length], ["Rated in the last 7 days", evals.filter(e => Date.parse(e.created) >= week).length]];
    const tileBox = el("div", { class: "dash-tiles" },
      ...tiles.map(([label, n]) => el("div", { class: "dash-tile" }, el("b", {}, n.toLocaleString()), el("span", {}, label))));
    // Day by day: new accounts (joined or first seen) and answers.
    const days = {};
    rows.forEach(r => { const d = r.joined || r.firstSeen; if (d) (days[d] = days[d] || { a: 0, e: 0 }).a++; });
    evals.forEach(e => { const d = day(e.created); if (d) (days[d] = days[d] || { a: 0, e: 0 }).e++; });
    const dayTable = el("table", { class: "admin-table" }, el("tr", {}, ...["Day", "New accounts", "Clips rated"].map(h => el("th", {}, h))),
      ...Object.keys(days).sort().reverse().slice(0, 60).map(d => el("tr", {}, el("td", {}, d), el("td", {}, String(days[d].a)), el("td", {}, String(days[d].e)))));
    const heads = ["Display name", "Joined", "First rating", "Last rating", "Clips rated", ...Object.values(DATASET), "Says they are", "Verified", "Agreed (research)"];
    const people_ = el("table", { class: "admin-table" }, el("tr", {}, ...heads.map(h => el("th", {}, h))),
      ...rows.map(r => el("tr", { title: r.uid }, el("td", {}, r.name),
        el("td", {}, r.joined || (r.firstSeen ? `not recorded (first seen ${r.firstSeen})` : "not recorded")),
        el("td", {}, r.first), el("td", {}, r.last), el("td", {}, String(r.n)),
        ...Object.keys(DATASET).map(c => el("td", {}, String(r[c]))), el("td", {}, r.reporter), el("td", {}, r.verified), el("td", {}, r.agreed))));
    $("#dash").replaceChildren(tileBox, el("h3", {}, "Each account"), el("div", { class: "table-scroll" }, people_),
                               el("h3", {}, "Day by day"), el("div", { class: "table-scroll" }, dayTable));
    say("#dash-say", `Loaded ${people.length} account${people.length === 1 ? "" : "s"} and ${evals.length} answer${evals.length === 1 ? "" : "s"}.`, "good");
  } catch (e) { say("#dash-say", e.message, "bad"); }
}
$("#dash-go").addEventListener("click", drawDashboard);

// ---- screening spots before raters see them (15 Nov 2026) ---------------------------
// findings/screening/README.md. The queue (with who wrote each version and the judges'
// verdicts) and the answers are admin-only Firestore documents; the clips are levelled
// files under clips/screen/ (tools/screen_spots.py export, copied by build_public.py).
const SC = { items: [], at: 0 };
const SC_NAMES = { coraal: "CORAAL", edacc: "EdAcc", scotus: "Supreme Court" };
const SC_SIGNAL = {
  dialect_edit: "dialect edit found", feature_lost: "Sonnet: an AAE feature was lost",
  smoothed: "Sonnet: smoothed into fluent text", llm_smooth: "Parakeet matches the reference, a speech-LLM engine doesn't",
  words_added: "words added", negation: "negation flip or contradiction", far_meaning: "large meaning distance",
  embed_vs_judge: "embedding and Sonnet disagree", engines_split: "all four engines differ",
  meaning_changed: "Sonnet: meaning changed", all_against: "all engines agree against the reference",
  doubt: "Sonnet doubts the reference", repair: "Sonnet's repair pass: reference looks wrong",
  record_wrong_cause: "Sonnet's cause: reference wrong", judges_disagree: "Sonnet and Qwen disagree",
  number_or_name: "a number or a name", short_word: "a short common word" };
const scClock = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
const scPad = { short: 1, long: 6 };
const scLabel = (interest, other) => other || (interest >= 4 ? "interesting" : interest == 3 ? "maybe" : "boring");

function scPlay(kind) {
  const audio = $("#sc-audio");
  const src = `clips/screen/${SC.items[SC.at].spot}-${kind}.mp3`;
  if (!audio.src.endsWith(src)) audio.src = src;
  audio.currentTime = 0;
  audio.play().catch(e => say("#sc-saved", "The clip didn't play: " + e.message, "bad"));
}

function scShow() {
  const it = SC.items[SC.at];
  const done = SC.items.filter(x => x.answer).length;
  $("#sc-title").textContent = `Spot ${SC.at + 1} of ${SC.items.length}`;
  $("#sc-where").textContent = `${SC_NAMES[it.corpus] || it.corpus}, ${it.recording} at ${scClock(it.start)}. ${done} screened.`;
  $("#sc-progress").style.width = `${100 * done / SC.items.length}%`;
  const len = k => Math.round(it.end - Math.max(0, it.start - scPad[k]) + scPad[k]);
  $("#sc-short").textContent = `Play ${len("short")} s`;
  $("#sc-long").textContent = `Longer ${len("long")} s`;
  const first = r => r.sources.includes("record") ? 0 : 1;
  $("#sc-rows").replaceChildren(...[...it.rows].sort((a, b) => first(a) - first(b)).map(r => {
    const who = el("td", { class: "sc-src" });
    r.sources.forEach((s, k) => { if (k) who.append(", "); who.append(s === "record" ? el("b", {}, "Record") : s); });
    const words = el("td", {});
    r.w.forEach((w, k) => { if (k) words.append(" "); words.append(r.u[k] ? el("mark", { class: "sc-diff" }, w) : w); });
    if (!r.w.length) words.append(el("i", {}, "(nothing)"));
    return el("tr", {}, who, words);
  }));
  const a = it.answer || {};
  document.querySelectorAll("#screener .sc-answers button").forEach(b => b.classList.toggle("on",
    Boolean((b.dataset.i && b.dataset.i === a.interest) || (b.dataset.o && b.dataset.o === a.label))));
  $("#sc-note").value = a.note || "";
  const said = a.label === "bug" ? "looks like our bug" : a.label === "inaudible" ? "can't make out the audio"
             : a.interest ? `${a.interest} of 5` : "";
  say("#sc-saved", said ? `Saved: ${said}` : "", said ? "good" : "");
  $("#screener .sc-why").open = false;
  const why = el("div", {});
  why.append(el("p", {}, `Score ${it.score}. How it got into this queue: ${it.pick}` +
    (it.suspect ? ` (held back as possibly our pipeline: ${it.suspect})` : "") + "."));
  const list = el("ul", {});
  Object.entries(it.why || {}).forEach(([k, v]) => list.append(el("li", {}, `${SC_SIGNAL[k] || k} (${v > 0 ? "+" : ""}${v})`)));
  if (!list.children.length) list.append(el("li", {}, "no signals"));
  why.append(list, el("p", {}, `Meaning distance ${it.distance === "" ? "not measured" : it.distance}` +
    (it.contradiction !== "" ? `, contradiction ${it.contradiction}` : "") + "."));
  const rv = it.reveal || {};
  const judges = el("ul", {});
  Object.entries(rv.sonnet || {}).forEach(([v, lab]) => {
    const row = it.rows.find(r => r.v === v);
    const q = (rv.qwen || {})[v];
    const li = el("li", {}, `${row ? row.sources.join(", ") : v}: Sonnet ${lab}${q ? `, Qwen ${q}` : ""}`);
    if ((rv.why || {})[v]) li.append(el("br"), el("span", { class: "hint" }, rv.why[v]));
    judges.append(li);
  });
  const raw = el("ul", { class: "hint" });
  Object.entries(it.texts || {}).forEach(([k, v]) => raw.append(el("li", {}, el("b", {}, k), `: ${v}`)));
  why.append(el("p", {}, "The judges:"), judges, el("p", {}, "As written, with punctuation:"), raw);
  $("#sc-why").replaceChildren(why);
}

function scGo(k) { if (k >= 0 && k < SC.items.length) { SC.at = k; $("#sc-audio").pause(); scShow(); } }
function scNext() {
  for (let k = 1; k <= SC.items.length; k++) { const j = (SC.at + k) % SC.items.length; if (!SC.items[j].answer) return scGo(j); }
  say("#sc-saved", "Every spot in the queue is screened.", "good");
}
async function scAnswer(interest, other) {
  const it = SC.items[SC.at];
  const a = { interest: other ? "" : interest, label: scLabel(Number(interest), other), note: $("#sc-note").value.trim().slice(0, 500),
              at: new Date().toISOString(), pick: it.pick };
  try { await Backend.saveScreenAnswer(it.spot, a); }
  catch (e) { return say("#sc-saved", "Not saved: " + e.message, "bad"); }
  it.answer = a;
  // A focused button would also be pressed by the next Space, which should only play.
  if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur();
  scShow();
  setTimeout(scNext, 350);
}

$("#screen-go").addEventListener("click", async () => {
  say("#screen-say", "Loading the queue…");
  try {
    const got = await Backend.loadScreening();
    if (!got.items.length) return say("#screen-say", "No queue uploaded yet: use \"Upload a new screening queue\" below.", "bad");
    SC.items = got.items.map(it => ({ ...it, answer: got.answers[it.spot] || null }));
    const first = SC.items.findIndex(x => !x.answer);
    SC.at = first < 0 ? 0 : first;
    $("#screener").hidden = false;
    say("#screen-say", "");
    scShow();
  } catch (e) { say("#screen-say", e.message, "bad"); }
});
$("#screen-csv").addEventListener("click", async () => {
  try {
    const got = await Backend.loadScreening();
    const pick = Object.fromEntries(got.items.map(it => [it.spot, it.pick]));
    const cols = ["spot", "label", "interest", "note", "at", "pick"];
    const rows = Object.entries(got.answers).map(([spot, a]) => ({ ...a, spot, pick: a.pick || pick[spot] || "" }))
                       .sort((x, y) => String(x.at).localeCompare(String(y.at)));
    const name = `screening-answers-${new Date().toISOString().slice(0, 10)}.csv`;
    download(name, [cols.join(","), ...rows.map(r => cols.map(c => csvCell(r[c])).join(","))].join("\r\n") + "\r\n");
    say("#screen-say", `${rows.length} answer${rows.length === 1 ? "" : "s"} in ${name}.`, "good");
  } catch (e) { say("#screen-say", e.message, "bad"); }
});
$("#screen-upload").addEventListener("click", async () => {
  const f = $("#screen-file").files[0];
  if (!f) return say("#screen-say", "Choose screening.json first.", "bad");
  try {
    const obj = JSON.parse(await f.text());
    const ids = Object.keys(obj.items || {});
    if (!ids.length || !ids.every(id => /^s[0-9a-f]{9}$/.test(id))) return say("#screen-say", "That isn't a screening.json from tools/screen_spots.py.", "bad");
    say("#screen-say", `Uploading ${ids.length} spots…`);
    const got = await Backend.uploadScreening(obj, n => say("#screen-say", `Uploaded ${n} of ${ids.length}…`));
    say("#screen-say", `Uploaded ${got.spots} spots; ${got.answers} answers from the laptop added; ${got.removed} old spots removed.`, "good");
  } catch (e) { say("#screen-say", e.message, "bad"); }
});
document.querySelectorAll("#screener .sc-answers button").forEach(b =>
  b.addEventListener("click", () => scAnswer(b.dataset.i, b.dataset.o)));
$("#sc-short").addEventListener("click", () => scPlay("short"));
$("#sc-long").addEventListener("click", () => scPlay("long"));
$("#sc-stop").addEventListener("click", () => $("#sc-audio").pause());
$("#sc-prev").addEventListener("click", () => scGo(SC.at - 1));
$("#sc-next").addEventListener("click", scNext);
document.addEventListener("keydown", e => {
  if ($("#screener").hidden || e.ctrlKey || e.metaKey || e.altKey) return;
  const t = e.target;
  if (t === $("#sc-note")) { if (e.key === "Escape") t.blur(); return; }
  if (t && /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) return;
  if (e.key === " ") { e.preventDefault(); scPlay("short"); }
  else if (e.key === "l" || e.key === "L") scPlay("long");
  else if (e.key.length === 1 && "12345".includes(e.key)) scAnswer(e.key);
  else if (e.key === "b" || e.key === "B") scAnswer("", "bug");
  else if (e.key === "0") scAnswer("", "inaudible");
  else if (e.key === "ArrowLeft") scGo(SC.at - 1);
  else if (e.key === "ArrowRight") scNext();
  else if (e.key === "n" || e.key === "N") { e.preventDefault(); $("#sc-note").focus(); }
});

siteNav($("#nav"), D.pages, "admin.html");
Backend.onUser(async u => {
  const no = text => { $("#admin").hidden = true; $("#not-admin").hidden = false; $("#not-admin").textContent = text; };
  if (Backend.mode === "off") return no("Accounts are not switched on yet on this site.");
  if (!u) return no("Please sign in first.");
  if (!(await Backend.isAdmin())) return no("This page is for the site's admin. Your account isn't one.");
  $("#not-admin").hidden = true;
  $("#admin").hidden = false;
});
