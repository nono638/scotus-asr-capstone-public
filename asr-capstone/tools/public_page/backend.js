// Accounts and evaluations for the public site, in one place, so every page uses the
// same calls. Two backends behind the same functions:
//
//   firebase  Firebase Authentication and Firestore, loaded from gstatic's CDN. Used
//             once hosting/firebase-config.js has an apiKey.
//   test      A pretend backend kept in this browser's localStorage. Used on
//             localhost while there is no Firebase config, or with ?test in the
//             address. It copies the checks in hosting/firestore.rules (the gate,
//             email checking, the admin, the 24-hour lock and the 24-hour reveal),
//             so the pages can be tried without a Firebase project. Nothing leaves
//             the computer.
//   off       No config and not on localhost: the pages say accounts are not on yet.
//
// Every call returns a promise. Errors are thrown as {code, message}, with the
// message in plain words for the page to show.

// Save each new account's join date (users/{uid}.created). On since 15 Nov 2026, when the
// rules that allow the field (hosting/firestore.rules, 13 Nov) were published; with the
// old rules a profile carrying it is refused, and sign-up would fail.
const SAVE_JOINED = true;

// The screening queue's documents ({order, data: the spot as JSON text}) as spots, in
// queue order. JSON text because Firestore cannot store the nested lists a spot holds.
function screeningItems(pairs) {
  return pairs.map(([id, d]) => ({ ...JSON.parse(d.data), spot: id, order: d.order }))
              .sort((a, b) => a.order - b.order);
}

const Backend = (() => {
  const CFG = window.SITE_CONFIG || {};
  const FIREBASE_VERSION = "12.19.0";
  // 1.1 (22 Nov 2026): the "what to judge" note, and difference / interest / comment.
  // 1.2 (23 Nov 2026): "the audio fits more than one version" (ambiguous), and Noah's blind
  // listening sample among the spots.
  // 1.3 (24 Nov 2026): "how clearly can you hear each and every word" (hearing) and "could the
  // audio fit more than one version" (fits, in place of ambiguous), asked once for the clip;
  // three answers for a version, reworded ("can't make out the audio" is no longer one).
  const GUIDELINES = "1.3";
  const LICENCE = { scotus: "CC BY 4.0", edacc: "CC BY-SA 4.0", coraal: "CC BY-NC-SA 4.0" };
  const ANSWERS = ["right", "harmless", "wrong"];
  const HEARING = ["clear", "difficult", "cant"], FITS = ["no", "possibly", "yes"];
  const VERSIONS = ["v1", "v2", "v3", "v4", "v5"];
  const FROM = ["targeted", "ordinary", "check", "link", "mine"];
  const PLAYED = ["short", "long"];
  const DAY = 24 * 3600 * 1000;
  // The shortest password the form and the test mode accept. 15 is what NIST
  // (SP 800-63B, 2025) asks for a password used on its own, and what
  // hosting/AUTH-REVIEW.md recommends; Noah may choose a shorter one. Set the same
  // number in Firebase: Authentication > Settings > Password policy.
  const MIN_PASSWORD = 15;
  // Tallies are published only for spots with this many raters, so anyone who can
  // read one (they answered it) sees at least three others.
  const TALLY_MIN = 4;

  const local = ["localhost", "127.0.0.1"].includes(location.hostname);
  const configured = !!(CFG.firebase && CFG.firebase.apiKey);
  let askedForTest = false;
  try {
    if (/[?&]test\b/.test(location.search)) sessionStorage.setItem("site.test", "1");
    askedForTest = sessionStorage.getItem("site.test") === "1";
  } catch (e) { /* storage blocked */ }
  const mode = local && (!configured || askedForTest) ? "test" : configured ? "firebase" : "off";

  const fail = (code, message) => { const e = new Error(message); e.code = code; e.ours = true; return e; };
  const GATE_MESSAGE = "Saving answers is open only to invited testers until CUNY's research office has reviewed the study. Your answers were not saved. You can still listen and look around.";
  const UNVERIFIED_MESSAGE = "Please confirm your email address first: use the link in the email we sent.";
  // The research agreement (Noah, 22 Nov 2026). A profile holds the version agreed to and
  // when; the rules refuse a rating from an account without it. Change the wording only
  // with a new version (and add it to the rules and site-decisions.md).
  const AGREEMENT = { version: "1.0", text: "I acknowledge that my responses are being collected for research purposes." };
  const AGREE_MESSAGE = "Your answers were not saved: please tick the research agreement at the top of this page first.";
  const LOCKED_MESSAGE = "This answer is locked: answers can be changed for 24 hours after they are first saved.";

  // The same checks as validEvaluation() in hosting/firestore.rules, so a page finds
  // a mistake before the database does.
  function checkEvaluation(spot, corpus, a) {
    const bad = [];
    if (!/^s[0-9a-f]{9}$/.test(spot)) bad.push("spot");
    if (!LICENCE[corpus]) bad.push("corpus");
    if (!FROM.includes(a.came_from)) bad.push("came_from");
    if (!Array.isArray(a.order) || a.order.length < 2 || a.order.length > 5 || a.order.some(v => !VERSIONS.includes(v))) bad.push("order");
    if (!a.answers || typeof a.answers !== "object" || Object.entries(a.answers).some(([k, v]) => !VERSIONS.includes(k) || !ANSWERS.includes(v))) bad.push("answers");
    if (a.best !== "" && !VERSIONS.includes(a.best)) bad.push("best");
    if (typeof a.punct !== "boolean") bad.push("punct");
    if (typeof a.punct_note !== "string" || a.punct_note.length > 500) bad.push("punct_note");
    if (typeof a.typed !== "string" || a.typed.length > 2000) bad.push("typed");
    if (!Array.isArray(a.played) || a.played.length > 2 || a.played.some(p => !PLAYED.includes(p))) bad.push("played");
    if (!Number.isInteger(a.seconds) || a.seconds < 0 || a.seconds > 86400) bad.push("seconds");
    // Optional since guidelines 1.1; "" and 0 mean not answered.
    const difference = a.difference === undefined ? "" : a.difference, interest = a.interest === undefined ? 0 : a.interest;
    const comment = a.comment === undefined ? "" : a.comment;
    if (!["", "words", "writing"].includes(difference)) bad.push("difference");
    if (!Number.isInteger(interest) || interest < 0 || interest > 5) bad.push("interest");
    if (typeof comment !== "string" || comment.length > 1000) bad.push("comment");
    // Guidelines 1.3: both questions and every version, unless the words can't be made out.
    const hearing = a.hearing, fits = a.fits === undefined ? "" : a.fits;
    if (!HEARING.includes(hearing)) bad.push("hearing");
    if (fits !== "" && !FITS.includes(fits)) bad.push("fits");
    if (hearing !== "cant") {
      if (fits === "") bad.push("fits");
      if (a.answers && Array.isArray(a.order) && Object.keys(a.answers).length !== a.order.length) bad.push("answers");
    }
    if (bad.length) throw fail("invalid", "Something in the answer isn't in the right form (" + bad.join(", ") + ").");
    return {
      uid: null, spot, corpus, licence: LICENCE[corpus], guidelines: GUIDELINES, came_from: a.came_from,
      order: a.order, answers: a.answers, best: a.best, punct: a.punct, punct_note: a.punct_note,
      typed: a.typed, played: a.played, seconds: a.seconds, difference, interest, comment, hearing, fits,
    };
  }
  function checkProfile(p) {
    const name = String(p.displayName || "").trim();
    if (name.length < 1 || name.length > 40) throw fail("invalid", "A display name needs 1 to 40 characters.");
    if (typeof p.court_reporter !== "boolean") throw fail("invalid", "Please say whether you are a court reporter.");
    const out = { displayName: name, court_reporter: p.court_reporter };
    if (!p.court_reporter) {
      if (typeof p.transcriptionist !== "boolean") throw fail("invalid", "Please say whether you are a transcriptionist.");
      out.transcriptionist = p.transcriptionist;
    }
    return out;
  }
  // What one spot's answers add up to, for publishTallies: per version, how many
  // raters gave each answer and how many starred it; and how many ticked punctuation.
  function tallyOf(evals) {
    const rows = {};
    let punct = 0;
    for (const e of evals) {
      for (const [v, a] of Object.entries(e.answers || {})) {
        rows[v] = rows[v] || { right: 0, harmless: 0, wrong: 0, cant_hear: 0, best: 0 };
        rows[v][a] += 1;
      }
      if (e.best) { rows[e.best] = rows[e.best] || { right: 0, harmless: 0, wrong: 0, cant_hear: 0, best: 0 }; rows[e.best].best += 1; }
      if (e.punct) punct += 1;
    }
    return { n: evals.length, rows, punct };
  }
  function bySpot(evals) {
    const out = {};
    evals.forEach(e => { (out[e.spot] = out[e.spot] || []).push(e); });
    return out;
  }

  // ---------------------------------------------------------------------------
  // The test backend
  // ---------------------------------------------------------------------------
  function testBackend() {
    const KEY = "site.testBackend";
    const empty = () => ({ users: {}, profiles: {}, evaluations: {}, reveals: {}, tallies: {}, coverage: {}, verified: {},
                           screening: {}, screen_answers: {},
                           mail: [], session: null, skewHours: 0,
                           config: { open_to_public: false, admins: [], allowlist: [] } });
    let memory = null;   // used when localStorage is blocked
    const load = () => {
      let db;
      try { const v = localStorage.getItem(KEY); db = v ? JSON.parse(v) : empty(); }
      catch (e) { db = memory || (memory = empty()); }
      // An older test store (the earlier rating page) lacks the new parts.
      return { ...empty(), ...db, config: { ...empty().config, ...(db.config || {}) } };
    };
    const save = db => { try { localStorage.setItem(KEY, JSON.stringify(db)); } catch (e) { memory = db; } };
    const listeners = [];
    const userOf = db => {
      const uid = db.session;
      if (!uid) return null;
      const u = Object.values(db.users).find(x => x.uid === uid);
      return u ? { uid: u.uid, email: u.email, verified: u.verified } : null;
    };
    const tell = () => { const u = userOf(load()); listeners.forEach(cb => cb(u)); };
    const later = v => new Promise(r => setTimeout(() => r(v), 30));
    const need = db => { const u = userOf(db); if (!u) throw fail("signed-out", "Please sign in first."); return u; };
    // "Now", moved forward by the test banner's "pretend 25 hours have passed".
    const nowMs = db => Date.now() + (db.skewHours || 0) * 3600 * 1000;
    const now = db => new Date(nowMs(db)).toISOString();
    const isAdmin = (db, u) => !!u && db.config.admins.includes(u.uid);
    const mayRate = (db, u) => !!u && u.verified && (db.config.open_to_public || db.config.allowlist.includes(u.uid));
    const longAgo = (db, u, spot) => {
      const e = u && db.evaluations[u.uid + "__" + spot];
      return !!e && Date.parse(e.created) < nowMs(db) - DAY;
    };

    return {
      onUser(cb) { listeners.push(cb); later().then(() => cb(userOf(load()))); },
      async signUp(email, password, profile) {
        const db = load();
        email = String(email).trim().toLowerCase();
        if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) throw fail("auth/invalid-email", "That doesn't look like an email address.");
        if (db.users[email]) throw fail("auth/email-already-in-use", "There is already an account with that email. Try signing in, or reset the password.");
        if (String(password).length < MIN_PASSWORD) throw fail("auth/password-does-not-meet-requirements", `Please use a password of at least ${MIN_PASSWORD} characters.`);
        const p = checkProfile(profile);
        const uid = "test" + Math.random().toString(36).slice(2, 12);
        db.users[email] = { uid, email, password, verified: false };
        db.profiles[uid] = { ...p, ...(SAVE_JOINED ? { created: now(db) } : {}),
                             ...(profile.agreed === true ? { agreed: AGREEMENT.version, agreed_at: now(db) } : {}), updated: now(db) };
        db.session = uid;
        db.mail.push({ to: email, kind: "verify", at: now(db) });
        save(db); tell();
        return later(userOf(db));
      },
      async signIn(email, password) {
        const db = load();
        const u = db.users[String(email).trim().toLowerCase()];
        if (!u || u.password !== password) throw fail("auth/invalid-credential", "That email and password don't match an account.");
        db.session = u.uid; save(db); tell();
        return later(userOf(db));
      },
      async signOut() { const db = load(); db.session = null; save(db); tell(); return later(); },
      async resetPassword(email) {
        const db = load();
        email = String(email).trim().toLowerCase();
        // Firebase says the same thing whether or not the account exists.
        if (db.users[email]) db.mail.push({ to: email, kind: "reset", at: now(db) });
        save(db); tell(); return later();
      },
      async resendVerification() {
        const db = load(); const u = need(db);
        db.mail.push({ to: u.email, kind: "verify", at: now(db) }); save(db); tell(); return later();
      },
      async refresh() { return later(userOf(load())); },
      async getProfile() { const db = load(); const u = need(db); return later(db.profiles[u.uid] || null); },
      async saveProfile(p) {
        const db = load(); const u = need(db);
        const old = db.profiles[u.uid] || {};
        db.profiles[u.uid] = { ...checkProfile(p), ...(old.created ? { created: old.created } : {}),
                               ...(old.agreed ? { agreed: old.agreed, agreed_at: old.agreed_at } : {}), updated: now(db) };
        save(db); return later();
      },
      async agree() {
        const db = load(); const u = need(db);
        if (!db.profiles[u.uid]) throw fail("invalid", "Please fill in your profile on your account page first.");
        Object.assign(db.profiles[u.uid], { agreed: AGREEMENT.version, agreed_at: now(db), updated: now(db) });
        save(db); return later();
      },
      async isOpen() { return later(!!load().config.open_to_public); },
      async now() { return later(nowMs(load())); },
      async getEvaluation(spot) { const db = load(); const u = need(db); return later(db.evaluations[u.uid + "__" + spot] || null); },
      async myEvaluations() {
        const db = load(); const u = need(db);
        return later(Object.values(db.evaluations).filter(r => r.uid === u.uid));
      },
      async saveEvaluation(spot, corpus, answer) {
        const db = load(); const u = need(db);
        const d = checkEvaluation(spot, corpus, answer);
        if (!u.verified) throw fail("unverified", UNVERIFIED_MESSAGE);
        if (!mayRate(db, u)) throw fail("gate", GATE_MESSAGE);
        if ((db.profiles[u.uid] || {}).agreed !== AGREEMENT.version) throw fail("agreement", AGREE_MESSAGE);
        const id = u.uid + "__" + spot;
        const old = db.evaluations[id];
        if (old && Date.parse(old.created) <= nowMs(db) - DAY) throw fail("locked", LOCKED_MESSAGE);
        db.evaluations[id] = { ...d, uid: u.uid, created: old ? old.created : now(db), updated: now(db) };
        save(db);
        return later({ created: !old, at: db.evaluations[id].created });
      },
      async getReveal(spot) { const db = load(); const u = need(db); return later(isAdmin(db, u) || longAgo(db, u, spot) ? db.reveals[spot] || null : null); },
      async getTally(spot) { const db = load(); const u = need(db); return later(isAdmin(db, u) || longAgo(db, u, spot) ? db.tallies[spot] || null : null); },
      async coverage() { const db = load(); need(db); return later({ ...db.coverage }); },
      async isAdmin() { const db = load(); return later(isAdmin(db, userOf(db))); },
      async allEvaluations() {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can see everyone's answers.");
        return later(Object.entries(db.evaluations).map(([id, r]) => ({ id, ...r })));
      },
      async allProfiles() {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can see the profiles.");
        return later(Object.entries(db.profiles).map(([uid, p]) => ({ uid, ...p })));
      },
      async listVerified() {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can see the verified marks.");
        return later({ ...db.verified });
      },
      async setVerified(uid, on, note) {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can set the verified mark.");
        db.verified[uid] = { verified: !!on, note: String(note || "").slice(0, 200), updated: now(db) };
        save(db); return later();
      },
      async uploadReveals(obj, progress) {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can upload reveals.");
        Object.assign(db.reveals, obj); save(db);
        if (progress) progress(Object.keys(obj).length);
        return later(Object.keys(obj).length);
      },
      async uploadScreening(obj, progress) {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can upload the screening queue.");
        const removed = Object.keys(db.screening).filter(id => !obj.items[id]).length;
        db.screening = { ...obj.items };
        let answers = 0;
        for (const [id, a] of Object.entries(obj.answers || {})) if (!db.screen_answers[id]) { db.screen_answers[id] = a; answers++; }
        save(db);
        if (progress) progress(Object.keys(obj.items).length);
        return later({ spots: Object.keys(obj.items).length, answers, removed });
      },
      async loadScreening() {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can screen spots.");
        return later({ items: screeningItems(Object.entries(db.screening)), answers: { ...db.screen_answers } });
      },
      async saveScreenAnswer(spot, a) {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can screen spots.");
        db.screen_answers[spot] = a; save(db); return later();
      },
      async publishTallies() {
        const db = load(); const u = need(db);
        if (!isAdmin(db, u)) throw fail("permission-denied", "Only the site's admin can publish tallies.");
        const groups = bySpot(Object.values(db.evaluations));
        db.coverage = {}; db.tallies = {};
        for (const [spot, evals] of Object.entries(groups)) {
          db.coverage[spot] = evals.length;
          if (evals.length >= TALLY_MIN) db.tallies[spot] = tallyOf(evals);
        }
        save(db);
        return later({ spots: Object.keys(groups).length, tallies: Object.keys(db.tallies).length });
      },
      async deleteEverything(password) {
        const db = load(); const u = need(db);
        if (db.users[u.email].password !== password) throw fail("auth/invalid-credential", "That password isn't right.");
        for (const [id, r] of Object.entries(db.evaluations)) if (r.uid === u.uid) delete db.evaluations[id];
        delete db.profiles[u.uid];
        delete db.users[u.email];
        db.session = null;
        save(db); tell();
        return later();
      },
      // Only in test mode: the switches the banner shows, and the pretend inbox.
      test: {
        state() { const db = load(); const u = userOf(db); return { user: u, config: db.config, mail: db.mail.slice(-3), skewHours: db.skewHours || 0,
                                                                   agreed: !!(u && db.profiles[u.uid] && db.profiles[u.uid].agreed) }; },
        set(key, on) {
          const db = load(); const u = userOf(db);
          if (key === "open_to_public") db.config.open_to_public = on;
          else if (key === "later") db.skewHours = on ? 25 : 0;
          else if (key === "agreed") {
            const p = u && db.profiles[u.uid];
            if (p && on) Object.assign(p, { agreed: AGREEMENT.version, agreed_at: now(db) });
            if (p && !on) { delete p.agreed; delete p.agreed_at; }
          }
          else if (u) {
            const list = db.config[key === "admin" ? "admins" : "allowlist"];
            const i = list.indexOf(u.uid);
            if (on && i < 0) list.push(u.uid);
            if (!on && i >= 0) list.splice(i, 1);
          }
          save(db); tell();
        },
        clickVerifyLink() {
          const db = load(); const u = userOf(db);
          // Like Firebase, nothing tells the page; it finds out when it asks (refresh).
          if (u) { db.users[u.email].verified = true; save(db); }
        },
        dump() { return load(); },
        wipe() { save(empty()); tell(); },
      },
    };
  }

  // ---------------------------------------------------------------------------
  // The Firebase backend
  // ---------------------------------------------------------------------------
  function firebaseBackend() {
    const base = `https://www.gstatic.com/firebasejs/${FIREBASE_VERSION}/`;
    const sdk = Promise.all([import(base + "firebase-app.js"), import(base + "firebase-auth.js"), import(base + "firebase-firestore.js")])
      .then(([app, auth, fs]) => {
        const a = app.initializeApp(CFG.firebase);
        return { A: auth, F: fs, auth: auth.getAuth(a), db: fs.getFirestore(a) };
      });
    const plainAuth = {
      "auth/email-already-in-use": "There is already an account with that email. Try signing in, or reset the password.",
      "auth/invalid-email": "That doesn't look like an email address.",
      "auth/weak-password": `Please use a password of at least ${MIN_PASSWORD} characters.`,
      "auth/password-does-not-meet-requirements": `Please use a password of at least ${MIN_PASSWORD} characters.`,
      "auth/invalid-credential": "That email and password don't match an account.",
      "auth/wrong-password": "That email and password don't match an account.",
      "auth/user-not-found": "That email and password don't match an account.",
      "auth/too-many-requests": "Too many tries. Please wait a few minutes and try again.",
      "auth/network-request-failed": "The network didn't answer. Are you online?",
      "auth/requires-recent-login": "Please sign out, sign in again, and then try once more.",
    };
    const wrap = e => {
      if (e && e.code && plainAuth[e.code]) return fail(e.code, plainAuth[e.code]);
      if (e && e.code === "permission-denied") return fail("permission-denied", "The database said no to that.");
      return fail((e && e.code) || "error", (e && e.message) || String(e));
    };
    const call = async f => { try { return await f(await sdk); } catch (e) { throw e && e.ours ? e : wrap(e); } };
    const userOf = u => u ? { uid: u.uid, email: u.email, verified: u.emailVerified } : null;
    const need = s => { if (!s.auth.currentUser) throw fail("signed-out", "Please sign in first."); return s.auth.currentUser; };
    const iso = v => v && v.toDate ? v.toDate().toISOString() : v;
    const plain = d => { const x = d.data(); return { ...x, created: iso(x.created), updated: iso(x.updated), ...(x.agreed_at ? { agreed_at: iso(x.agreed_at) } : {}) }; };
    const verifyLink = () => ({ url: new URL("account.html", location.href.replace(/\/recordings\/[^/]+\/.*$/, "/")).href });
    // A read the rules may refuse ("not yet"): null instead of an error.
    const maybe = async f => { try { return await f(); } catch (e) { if (e && e.code === "permission-denied") return null; throw e; } };

    // Why a save was refused, in plain words (hosting/AUTH-REVIEW.md, risk 1). A
    // tester can't read config/access, so "not invited" and "a rules mistake" can't
    // be told apart from here; the message says both.
    async function whyRefused(s, old) {
      const u = s.auth.currentUser;
      if (!u || !u.emailVerified) return fail("unverified", UNVERIFIED_MESSAGE);
      if (old && old.exists()) {
        const c = old.data().created;
        if (c && c.toMillis && c.toMillis() <= Date.now() - DAY) return fail("locked", LOCKED_MESSAGE);
      }
      let open = false;
      try { const p = await s.F.getDoc(s.F.doc(s.db, "config", "public")); open = p.exists() && p.data().open_to_public === true; } catch (e) { /* ignore */ }
      if (open) {
        let agreed = false;
        try { const p = await s.F.getDoc(s.F.doc(s.db, "users", u.uid)); agreed = p.exists() && p.data().agreed === AGREEMENT.version; } catch (e) { agreed = true; }
        if (!agreed) return fail("agreement", AGREE_MESSAGE);
      }
      if (!open) return fail("gate", "Your answers were not saved. Saving is open only to invited testers until CUNY's research office has reviewed the study. If you were invited, this may be a problem with the site's database rules: please tell the site's owner.");
      return fail("permission-denied", "The database refused to save this answer. Please reload the page and try again; if it keeps happening, tell the site's owner.");
    }

    return {
      onUser(cb) { sdk.then(s => s.A.onAuthStateChanged(s.auth, u => cb(userOf(u)))).catch(() => cb(null)); },
      signUp: (email, password, profile) => call(async s => {
        const p = checkProfile(profile);
        if (String(password).length < MIN_PASSWORD) throw fail("auth/weak-password", plainAuth["auth/weak-password"]);
        const cred = await s.A.createUserWithEmailAndPassword(s.auth, String(email).trim(), password);
        await s.F.setDoc(s.F.doc(s.db, "users", cred.user.uid),
          { ...p, ...(SAVE_JOINED ? { created: s.F.serverTimestamp() } : {}),
            ...(profile.agreed === true ? { agreed: AGREEMENT.version, agreed_at: s.F.serverTimestamp() } : {}),
            updated: s.F.serverTimestamp() });
        await s.A.sendEmailVerification(cred.user, verifyLink());
        return userOf(cred.user);
      }),
      signIn: (email, password) => call(async s => userOf((await s.A.signInWithEmailAndPassword(s.auth, String(email).trim(), password)).user)),
      signOut: () => call(s => s.A.signOut(s.auth)),
      resetPassword: email => call(s => s.A.sendPasswordResetEmail(s.auth, String(email).trim())),
      resendVerification: () => call(s => s.A.sendEmailVerification(need(s), verifyLink())),
      // After the email link is clicked: reload the user, and get a new token so the
      // database sees email_verified too.
      refresh: () => call(async s => {
        const u = s.auth.currentUser;
        if (!u) return null;
        await s.A.reload(u);
        await u.getIdToken(true);
        return userOf(s.auth.currentUser);
      }),
      getProfile: () => call(async s => {
        const snap = await s.F.getDoc(s.F.doc(s.db, "users", need(s).uid));
        return snap.exists() ? plain(snap) : null;
      }),
      saveProfile: p => call(async s => {
        const ref = s.F.doc(s.db, "users", need(s).uid);
        // Keep the join date: the rules refuse a save that drops or changes it.
        const old = SAVE_JOINED ? (await s.F.getDoc(ref)).data() : null;
        return s.F.setDoc(ref, { ...checkProfile(p), ...(old && old.created ? { created: old.created } : {}),
                                 ...(old && old.agreed ? { agreed: old.agreed, agreed_at: old.agreed_at } : {}),
                                 updated: s.F.serverTimestamp() });
      }),
      // The research agreement: the version and the server's time, on the person's own profile.
      agree: () => call(async s => {
        const ref = s.F.doc(s.db, "users", need(s).uid);
        if (!(await s.F.getDoc(ref)).exists()) throw fail("invalid", "Please fill in your profile on your account page first.");
        return s.F.updateDoc(ref, { agreed: AGREEMENT.version, agreed_at: s.F.serverTimestamp(), updated: s.F.serverTimestamp() });
      }),
      isOpen: () => call(async s => {
        const snap = await s.F.getDoc(s.F.doc(s.db, "config", "public"));
        return snap.exists() && snap.data().open_to_public === true;
      }),
      now: () => Promise.resolve(Date.now()),
      getEvaluation: spot => call(async s => {
        const snap = await s.F.getDoc(s.F.doc(s.db, "evaluations", need(s).uid + "__" + spot));
        return snap.exists() ? plain(snap) : null;
      }),
      myEvaluations: () => call(async s => {
        const q = s.F.query(s.F.collection(s.db, "evaluations"), s.F.where("uid", "==", need(s).uid));
        return (await s.F.getDocs(q)).docs.map(plain);
      }),
      saveEvaluation: (spot, corpus, answer) => call(async s => {
        const u = need(s);
        const d = { ...checkEvaluation(spot, corpus, answer), uid: u.uid };
        if (!u.emailVerified) {
          // The link may have been clicked in another tab: ask Firebase again first.
          await s.A.reload(u);
          if (!s.auth.currentUser.emailVerified) throw fail("unverified", UNVERIFIED_MESSAGE);
          await u.getIdToken(true);
        }
        const ref = s.F.doc(s.db, "evaluations", u.uid + "__" + spot);
        const old = await s.F.getDoc(ref);
        const write = () => old.exists()
          ? s.F.updateDoc(ref, { ...d, updated: s.F.serverTimestamp() })
          : s.F.setDoc(ref, { ...d, created: s.F.serverTimestamp(), updated: s.F.serverTimestamp() });
        try { await write(); }
        catch (e) {
          if (e.code !== "permission-denied") throw e;
          // An out-of-date sign-in token (still "unverified") is the usual cause: get
          // a fresh one and try once more before saying no.
          try { await u.getIdToken(true); await write(); }
          catch (e2) { if (e2.code === "permission-denied") throw await whyRefused(s, old); throw e2; }
        }
        const now = await s.F.getDoc(ref);
        return { created: !old.exists(), at: iso(now.data().created) };
      }),
      getReveal: spot => call(s => maybe(async () => {
        need(s);
        const snap = await s.F.getDoc(s.F.doc(s.db, "reveals", spot));
        return snap.exists() ? snap.data() : null;
      })),
      getTally: spot => call(s => maybe(async () => {
        need(s);
        const snap = await s.F.getDoc(s.F.doc(s.db, "tallies", spot));
        return snap.exists() ? snap.data() : null;
      })),
      coverage: () => call(async s => {
        need(s);
        const snap = await s.F.getDoc(s.F.doc(s.db, "stats", "coverage"));
        return snap.exists() ? (snap.data().n || {}) : {};
      }),
      // Only an admin may read config/access, so trying is the test.
      isAdmin: () => call(async s => {
        if (!s.auth.currentUser) return false;
        try { await s.F.getDoc(s.F.doc(s.db, "config", "access")); return true; } catch (e) { return false; }
      }),
      allEvaluations: () => call(async s => {
        need(s);
        return (await s.F.getDocs(s.F.collection(s.db, "evaluations"))).docs.map(d => ({ id: d.id, ...plain(d) }));
      }),
      allProfiles: () => call(async s => {
        need(s);
        return (await s.F.getDocs(s.F.collection(s.db, "users"))).docs.map(d => ({ uid: d.id, ...plain(d) }));
      }),
      listVerified: () => call(async s => {
        need(s);
        const out = {};
        (await s.F.getDocs(s.F.collection(s.db, "verified"))).docs.forEach(d => { out[d.id] = plain(d); });
        return out;
      }),
      setVerified: (uid, on, note) => call(s => s.F.setDoc(s.F.doc(s.db, "verified", uid),
        { verified: !!on, note: String(note || "").slice(0, 200), updated: s.F.serverTimestamp() })),
      // transcript-sources.json from tools/build_spots.py, in batches (Firestore takes 500 writes a batch).
      uploadReveals: (obj, progress) => call(async s => {
        need(s);
        const ids = Object.keys(obj);
        for (let i = 0; i < ids.length; i += 400) {
          const b = s.F.writeBatch(s.db);
          ids.slice(i, i + 400).forEach(id => b.set(s.F.doc(s.db, "reveals", id), obj[id]));
          await b.commit();
          if (progress) progress(Math.min(ids.length, i + 400));
        }
        return ids.length;
      }),
      // Noah's screening queue (tools/screen_spots.py export): every queue document is
      // replaced, and answers he gave on the laptop's page are added where none is saved
      // here yet. Admin only (hosting/firestore.rules).
      uploadScreening: (obj, progress) => call(async s => {
        need(s);
        const ids = Object.keys(obj.items);
        const old = (await s.F.getDocs(s.F.collection(s.db, "screening"))).docs.map(d => d.id).filter(id => !obj.items[id]);
        const have = new Set((await s.F.getDocs(s.F.collection(s.db, "screen_answers"))).docs.map(d => d.id));
        const writes = ids.map(id => b => b.set(s.F.doc(s.db, "screening", id), obj.items[id]));
        const answers = Object.entries(obj.answers || {}).filter(([id]) => !have.has(id));
        answers.forEach(([id, a]) => writes.push(b => b.set(s.F.doc(s.db, "screen_answers", id), a)));
        old.forEach(id => writes.push(b => b.delete(s.F.doc(s.db, "screening", id))));
        for (let i = 0; i < writes.length; i += 400) {
          const b = s.F.writeBatch(s.db);
          writes.slice(i, i + 400).forEach(w => w(b));
          await b.commit();
          if (progress) progress(Math.min(ids.length, i + 400));
        }
        return { spots: ids.length, answers: answers.length, removed: old.length };
      }),
      loadScreening: () => call(async s => {
        need(s);
        const [q, a] = await Promise.all([s.F.getDocs(s.F.collection(s.db, "screening")),
                                          s.F.getDocs(s.F.collection(s.db, "screen_answers"))]);
        const answers = {};
        a.docs.forEach(d => { answers[d.id] = d.data(); });
        return { items: screeningItems(q.docs.map(d => [d.id, d.data()])), answers };
      }),
      saveScreenAnswer: (spot, a) => call(s => s.F.setDoc(s.F.doc(s.db, "screen_answers", spot), a)),
      // Every spot's count of raters (stats/coverage), and a tally for each spot with
      // TALLY_MIN or more raters. Reads every evaluation once. tools/publish_tallies.py does the
      // same once a day: change both together.
      publishTallies: () => call(async s => {
        need(s);
        const evals = (await s.F.getDocs(s.F.collection(s.db, "evaluations"))).docs.map(d => d.data());
        const groups = bySpot(evals);
        const coverage = {};
        const writes = [];
        for (const [spot, list] of Object.entries(groups)) {
          coverage[spot] = list.length;
          if (list.length >= TALLY_MIN) writes.push([spot, tallyOf(list)]);
        }
        for (let i = 0; i < writes.length; i += 400) {
          const b = s.F.writeBatch(s.db);
          writes.slice(i, i + 400).forEach(([spot, t]) => b.set(s.F.doc(s.db, "tallies", spot), t));
          await b.commit();
        }
        await s.F.setDoc(s.F.doc(s.db, "stats", "coverage"), { n: coverage });
        return { spots: Object.keys(groups).length, tallies: writes.length };
      }),
      deleteEverything: password => call(async s => {
        const u = need(s);
        await s.A.reauthenticateWithCredential(u, s.A.EmailAuthProvider.credential(u.email, password));
        const q = s.F.query(s.F.collection(s.db, "evaluations"), s.F.where("uid", "==", u.uid));
        for (const d of (await s.F.getDocs(q)).docs) await s.F.deleteDoc(d.ref);
        await s.F.deleteDoc(s.F.doc(s.db, "users", u.uid));
        await s.A.deleteUser(u);
      }),
    };
  }

  function offBackend() {
    const no = () => Promise.reject(fail("off", "Accounts are not switched on yet on this site."));
    return {
      onUser(cb) { setTimeout(() => cb(null), 0); },
      signUp: no, signIn: no, signOut: no, resetPassword: no, resendVerification: no, refresh: () => Promise.resolve(null),
      getProfile: no, saveProfile: no, agree: no, isOpen: () => Promise.resolve(false), now: () => Promise.resolve(Date.now()),
      getEvaluation: no, myEvaluations: no, saveEvaluation: no, getReveal: () => Promise.resolve(null),
      getTally: () => Promise.resolve(null), coverage: () => Promise.resolve({}), isAdmin: () => Promise.resolve(false),
      allEvaluations: no, allProfiles: no, listVerified: no, setVerified: no, uploadReveals: no, publishTallies: no,
      uploadScreening: no, loadScreening: no, saveScreenAnswer: no, deleteEverything: no,
    };
  }

  const impl = mode === "test" ? testBackend() : mode === "firebase" ? firebaseBackend() : offBackend();
  return { mode, LICENCE, ANSWERS, MIN_PASSWORD, DAY, GATE_MESSAGE, AGREEMENT, contactEmail: CFG.contactEmail || "", ...impl };
})();
