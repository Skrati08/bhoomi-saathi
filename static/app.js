// Bhoomi Saathi call screen.
// Speech in: Wispr Flow (through our server, which holds the key) when
// WISPR_API_KEY is set, otherwise the browser's built-in speech recognition.
// Speech out: the browser's built-in voices. Typing is a fallback, never the main path.

const SPEECH_LANG = { en: "en-IN", hi: "hi-IN", te: "te-IN" };
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

const el = (id) => document.getElementById(id);
const state = {
  lang: "te",
  callId: null,
  inCall: false,
  slow: false,
  mode: "idle", // idle | listening | thinking | speaking
  recognizer: null,
  recorder: null,
  useWispr: false,
  silentTries: 0,
};

// ---------- setup ----------

async function init() {
  const [regions, status] = await Promise.all([
    fetch("/api/regions").then((r) => r.json()),
    fetch("/api/status").then((r) => r.json()),
  ]);
  el("region").innerHTML = regions
    .map((r) => `<option value="${r.id}" data-lang="${r.lang}">${r.district}, ${r.state}</option>`)
    .join("");
  el("region").addEventListener("change", () => {
    setLang(el("region").selectedOptions[0].dataset.lang);
  });
  setLang("te");

  state.useWispr = status.WISPR_API_KEY.set && !!(navigator.mediaDevices && window.TurnRecorder);
  const notes = Object.entries(status)
    .filter(([, s]) => !s.set)
    .map(([k, s]) => `<b>${k}</b>: ${s.without_key}`);
  if (state.useWispr) notes.unshift("Speech recognition: <b>Wispr Flow</b>");
  else if (!Recognition) notes.unshift("This browser has no speech recognition. Use Chrome or Edge for voice, or type below.");
  if (notes.length) {
    el("keys").innerHTML = notes.join(" · ");
    el("keys").hidden = false;
  }

  document.querySelectorAll("#langs button").forEach((b) =>
    b.addEventListener("click", () => setLang(b.dataset.lang)),
  );
  el("talk").addEventListener("click", onTalk);
  el("end").addEventListener("click", endCall);
  document.querySelectorAll("[data-cmd]").forEach((b) =>
    b.addEventListener("click", () => sendTurn(b.dataset.cmd, 1)),
  );
  el("typeForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const text = el("typed").value.trim();
    if (!text) return;
    el("typed").value = "";
    if (!state.inCall) startCall().then(() => sendTurn(text, 1));
    else sendTurn(text, 1);
  });
}

function setLang(lang) {
  state.lang = lang;
  document.querySelectorAll("#langs button").forEach((b) => b.classList.toggle("on", b.dataset.lang === lang));
}

function setMode(mode) {
  state.mode = mode;
  const talk = el("talk");
  talk.classList.remove("listening", "speaking", "thinking");
  if (mode !== "idle") talk.classList.add(mode);
  const labels = {
    idle: state.inCall ? "Tap to speak" : "Tap to call",
    listening: "Listening…",
    thinking: "Thinking…",
    speaking: "Speaking · tap to interrupt",
  };
  el("talkLabel").textContent = labels[mode];
}

// ---------- call flow ----------

async function onTalk() {
  if (!state.inCall) return startCall();
  if (state.mode === "speaking") {
    // Barge-in: the caller can cut the assistant off at any time.
    speechSynthesis.cancel();
    return listen();
  }
  if (state.mode === "listening") {
    // With Wispr, a tap ends the turn and sends what was said.
    if (state.recorder) return state.recorder.stop();
    return stopListening();
  }
  listen();
}

async function startCall() {
  state.inCall = true;
  el("log").innerHTML = "";
  el("smsCard").hidden = true;
  const res = await post("/api/call/start", {
    region: el("region").value,
    lang: state.lang,
    phone: el("phone").value,
  });
  handleReply(res);
}

async function sendTurn(text, confidence, via) {
  if (!state.callId) return;
  stopListening();
  speechSynthesis.cancel();
  addLog("caller", text, confidence, via);
  setMode("thinking");
  const res = await post("/api/call/turn", { call_id: state.callId, text, confidence });
  handleReply(res);
}

function handleReply(res) {
  if (res.detail) {
    addLog("assistant", res.detail);
    return endCall();
  }
  state.callId = res.call_id;
  state.slow = res.slow;
  if (res.lang !== state.lang) setLang(res.lang);
  addLog("assistant", res.say);
  renderFacts(res);
  if (res.sms) showSms(res.sms);
  speak(res.say, () => {
    if (res.done) return endCall(true);
    if (state.inCall) listen();
  });
}

function endCall(keepLog) {
  state.inCall = false;
  state.callId = null;
  stopListening();
  speechSynthesis.cancel();
  setMode("idle");
  if (keepLog !== true) addLog("assistant", "Call ended.");
}

// ---------- speech out ----------

function pickVoice(lang) {
  const voices = speechSynthesis.getVoices();
  const code = SPEECH_LANG[lang];
  return voices.find((v) => v.lang === code) || voices.find((v) => v.lang.startsWith(lang)) || null;
}

function speak(text, done) {
  if (!("speechSynthesis" in window)) return done && done();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = SPEECH_LANG[state.lang];
  const voice = pickVoice(state.lang);
  if (voice) utter.voice = voice;
  utter.rate = state.slow ? 0.8 : 0.95; // slightly slower than normal by default
  let finished = false;
  const finish = () => {
    if (finished) return;
    finished = true;
    setMode("idle");
    done && done();
  };
  utter.onend = finish;
  utter.onerror = finish;
  setMode("speaking");
  speechSynthesis.speak(utter);
  if (!voice) {
    // No voice installed for this language: the text is on screen, so move on.
    setTimeout(finish, 400);
  }
}

// ---------- speech in ----------

function listen() {
  if (state.useWispr) return listenWispr();
  if (!Recognition) {
    el("typed").focus();
    return setMode("idle");
  }
  stopListening();
  const rec = new Recognition();
  rec.lang = SPEECH_LANG[state.lang];
  rec.interimResults = false;
  rec.maxAlternatives = 1;
  let heard = false;
  rec.onresult = (e) => {
    heard = true;
    state.silentTries = 0;
    const alt = e.results[0][0];
    // Some browsers report 0 when they don't measure confidence; treat that as unknown.
    const confidence = alt.confidence > 0 ? alt.confidence : null;
    sendTurn(alt.transcript, confidence);
  };
  rec.onerror = (e) => {
    if (e.error === "not-allowed") addLog("assistant", "Microphone permission was denied. You can type instead.");
  };
  rec.onend = () => {
    if (state.recognizer === rec) state.recognizer = null;
    if (heard || !state.inCall) return;
    // Silence: wait patiently once, then tell the server we heard nothing.
    state.silentTries += 1;
    if (state.silentTries < 2) return listen();
    state.silentTries = 0;
    sendTurn("", 0);
  };
  state.recognizer = rec;
  setMode("listening");
  rec.start();
}

async function listenWispr() {
  stopListening();
  const rec = new TurnRecorder();
  state.recorder = rec;
  setMode("listening");
  let result;
  try {
    result = await rec.start();
  } catch (e) {
    state.recorder = null;
    addLog("assistant", "Microphone permission was denied. You can type instead.");
    return setMode("idle");
  }
  if (result.reason === "abort" || state.recorder !== rec || !state.inCall) return;
  state.recorder = null;

  if (!result.wav) {
    // Silence: wait patiently once, then tell the server we heard nothing.
    state.silentTries += 1;
    if (state.silentTries < 2) return listenWispr();
    state.silentTries = 0;
    return sendTurn("", 0);
  }
  state.silentTries = 0;
  setMode("thinking");
  const url = `/api/transcribe?lang=${state.lang}&call_id=${encodeURIComponent(state.callId || "")}`;
  let data = {};
  let ok = false;
  try {
    const r = await fetch(url, { method: "POST", headers: { "Content-Type": "audio/wav" }, body: result.wav });
    data = await r.json();
    ok = r.ok;
  } catch (e) {
    data = { detail: "Network problem." };
  }
  if (!ok) {
    // Keep the call going: fall back to the browser's own speech recognition.
    addLog("assistant", `Wispr Flow: ${data.detail || "error"}. Switching to the browser's speech recognition.`);
    state.useWispr = false;
    return listen();
  }
  // Wispr returns no confidence score; an empty transcript is handled as noise by the server.
  sendTurn(data.text, null, "Wispr Flow");
}

function stopListening() {
  const rec = state.recognizer;
  state.recognizer = null;
  if (rec) {
    rec.onend = null;
    rec.abort();
  }
  const recorder = state.recorder;
  state.recorder = null;
  if (recorder) recorder.abort();
  if (state.mode === "listening") setMode("idle");
}

// ---------- rendering ----------

function addLog(who, text, confidence, via) {
  const li = document.createElement("li");
  li.className = who;
  const heard = confidence != null && confidence < 1 ? ` · heard with ${Math.round(confidence * 100)}% confidence` : "";
  const meta = who === "caller" ? `You${via ? ` · ${via}` : ""}${heard}` : "Bhoomi Saathi";
  li.innerHTML = `<span class="meta">${meta}</span>`;
  li.appendChild(document.createTextNode(text || "(silence)"));
  el("log").appendChild(li);
  li.scrollIntoView({ block: "nearest" });
}

const FACT_NAMES = {
  district: "District", soil: "Soil", rainfall: "Rainfall", terrain: "Terrain", season: "Season",
  crop: "Crop", symptom: "Symptom", insects: "Insects", method: "Method", area: "Land (m²)",
  slope: "Slope", water: "Watering", sunlight: "Sunlight", water_source: "Water source", forecast: "Forecast",
};
const SOURCE_NAMES = { caller: "you said", data: "local data", profile: "your profile" };

function renderFacts(res) {
  const facts = Object.entries(res.facts || {});
  el("facts").innerHTML = facts.length
    ? facts
        .map(([k, f]) => `<li><span><b>${FACT_NAMES[k] || k}</b>: ${String(f.value).replaceAll("_", " ")}</span><span class="src ${f.source}">${SOURCE_NAMES[f.source] || f.source}</span></li>`)
        .join("")
    : '<li class="empty">Nothing yet.</li>';
  el("qcount").textContent = res.need
    ? `Need: ${res.need.replace("_", " ")} · follow-up questions asked: ${res.questions_asked} of 3`
    : "";
}

async function showSms(text) {
  el("smsCard").hidden = false;
  el("smsText").textContent = text;
  const status = await fetch("/api/status").then((r) => r.json());
  el("smsStatus").textContent = status.SMS_API_KEY.set ? "Sent by SMS." : status.SMS_API_KEY.without_key;
}

async function post(url, body) {
  try {
    const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    return await r.json();
  } catch (e) {
    return { detail: "Network problem. Please try again." };
  }
}

speechSynthesis && speechSynthesis.addEventListener && speechSynthesis.addEventListener("voiceschanged", () => {});
init();
