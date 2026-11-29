import React, { useState, useRef, useEffect } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";
import { transitionCard } from "./continuity.mjs";
const locales = {
  en: "en-IN",
  te: "te-IN",
  hi: "hi-IN",
  "te-en": "te-IN",
  "hi-en": "hi-IN",
  "te-hi": "te-IN",
  "te-hi-en": "te-IN",
};
const ui = {
  en: [
    "Speak about your application",
    "Start recording",
    "Stop recording",
    "Paste SMS or type",
    "Upload screenshot",
    "Confirm",
    "Edit / try again",
    "Listen again",
    "Get safe next steps",
    "Start again",
    "What did you receive?",
    "Your action card",
    "Copy officer script",
    "Review the text before confirming.",
    "Listening…",
  ],
  te: [
    "మీ దరఖాస్తు గురించి చెప్పండి",
    "మాట్లాడండి",
    "ఆపండి",
    "సందేశం ఇక్కడ రాయండి",
    "చిత్రం జోడించండి",
    "అవును",
    "మళ్లీ చెప్పండి",
    "మళ్లీ వినండి",
    "తర్వాత ఏం చేయాలి?",
    "మళ్లీ మొదలు",
    "మీకు ఏ సందేశం వచ్చింది?",
    "మీ తర్వాతి పనులు",
    "అధికారికి చెప్పాల్సింది కాపీ చేయండి",
    "సరిగా ఉందో చూడండి.",
    "వింటున్నాను…",
  ],
  hi: [
    "अपने आवेदन के बारे में बताएं",
    "बोलना शुरू करें",
    "रोकें",
    "संदेश लिखें या पेस्ट करें",
    "स्क्रीनशॉट जोड़ें",
    "हाँ",
    "फिर बोलें",
    "फिर सुनें",
    "आगे क्या करें?",
    "फिर शुरू करें",
    "आपको क्या संदेश मिला?",
    "आगे के कदम",
    "अधिकारी के लिए संदेश कॉपी करें",
    "पुष्टि से पहले देखें।",
    "सुन रहा हूँ…",
  ],
  "te-en": [
    "మీ application గురించి చెప్పండి",
    "Speak చేయండి",
    "Stop చేయండి",
    "SMS paste లేదా type చేయండి",
    "Screenshot upload చేయండి",
    "Confirm",
    "మళ్లీ record చేయండి",
    "మళ్లీ వినండి",
    "Next steps చెప్పండి",
    "Start again",
    "మీకు ఏ message వచ్చింది?",
    "మీ Action Card",
    "Officer script copy చేయండి",
    "Text సరిగ్గా ఉందో confirm చేయండి.",
    "Listening…",
  ],
  "hi-en": [
    "अपने application के बारे में बताएं",
    "Speak करें",
    "Stop करें",
    "SMS paste या type करें",
    "Screenshot upload करें",
    "Confirm",
    "फिर record करें",
    "फिर सुनें",
    "Next steps बताएं",
    "Start again",
    "क्या message मिला?",
    "आपका Action Card",
    "Officer script copy करें",
    "Text check करके confirm करें।",
    "Listening…",
  ],
};
ui["te-hi"] = ui.te;
ui["te-hi-en"] = ui["te-en"];
const extra = {
  en: [
    "Back",
    "Next",
    "Review again",
    "Understanding…",
    "Speaking…",
    "Ready to listen",
    "Say next, back or repeat, or explain more.",
    "Say yes or no, or use the buttons.",
    "Paste a notice or explain. Remove personal IDs.",
    "Use notice",
    "Use my explanation",
    "Try a fictional demo",
  ],
  "te-en": [
    "Back",
    "Next",
    "మళ్లీ చూడండి",
    "అర్థం చేసుకుంటున్నాను…",
    "చెప్తున్నాను…",
    "మీరు చెప్పండి",
    "Next, back లేదా repeat అని చెప్పండి.",
    "Yes లేదా no చెప్పండి.",
    "Notice paste చేయండి. Personal IDs తీసేయండి.",
    "Notice వాడండి",
    "నా explanation వాడండి",
    "Demo చూడండి",
  ],
  te: [
    "వెనక్కి",
    "తర్వాత",
    "మళ్లీ చూడండి",
    "అర్థం చేసుకుంటున్నాను…",
    "చెబుతున్నాను…",
    "మీరు చెప్పండి",
    "తర్వాత, వెనక్కి లేదా మళ్లీ చెప్పండి అనండి.",
    "అవును లేదా కాదు అని చెప్పండి.",
    "సందేశం రాయండి. గుర్తింపు సంఖ్యలు తీసేయండి.",
    "సందేశం వాడండి",
    "నా మాటలు వాడండి",
    "ఉదాహరణ చూడండి",
  ],
  hi: [
    "पीछे",
    "आगे",
    "फिर देखें",
    "समझ रहा हूँ…",
    "बता रहा हूँ…",
    "आप बोलें",
    "आगे, पीछे या दोबारा बोलें।",
    "हाँ या नहीं बोलें।",
    "संदेश लिखें। निजी नंबर हटाएं।",
    "संदेश लें",
    "मेरी बात लें",
    "उदाहरण देखें",
  ],
  "hi-en": [
    "Back",
    "Next",
    "फिर देखें",
    "समझ रहा हूँ…",
    "बता रहा हूँ…",
    "आप बोलें",
    "Next, back या repeat बोलें।",
    "Yes या no बोलें।",
    "Notice paste करें। Personal IDs हटाएं।",
    "Notice लें",
    "मेरी explanation लें",
    "Demo देखें",
  ],
};
extra["te-hi"] = extra.te;
extra["te-hi-en"] = extra["te-en"];
async function api(path, opts = {}) {
  const r = await fetch("/api" + path, opts);
  if (!r.ok) {
    let msg = "Request failed";
    try {
      msg = (await r.json()).detail || msg;
    } catch {}
    throw Error(typeof msg === "string" ? msg : "Invalid request");
  }
  return r;
}
const post = (path, data) =>
  api(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
function wav(chunks, rate) {
  const n = chunks.reduce((a, b) => a + b.length, 0),
    data = new Float32Array(n);
  let pos = 0;
  for (const c of chunks) {
    data.set(c, pos);
    pos += c.length;
  }
  const ratio = rate / 16000,
    len = Math.floor(n / ratio),
    buf = new ArrayBuffer(44 + len * 2),
    v = new DataView(buf);
  const str = (o, s) =>
    [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  str(0, "RIFF");
  v.setUint32(4, 36 + len * 2, true);
  str(8, "WAVE");
  str(12, "fmt ");
  v.setUint32(16, 16, true);
  v.setUint16(20, 1, true);
  v.setUint16(22, 1, true);
  v.setUint32(24, 16000, true);
  v.setUint32(28, 32000, true);
  v.setUint16(32, 2, true);
  v.setUint16(34, 16, true);
  str(36, "data");
  v.setUint32(40, len * 2, true);
  for (let i = 0; i < len; i++) {
    let start = Math.floor(i * ratio),
      end = Math.max(start + 1, Math.floor((i + 1) * ratio)),
      sum = 0;
    for (let j = start; j < end && j < n; j++) sum += data[j];
    let s = Math.max(-1, Math.min(1, sum / (end - start)));
    v.setInt16(44 + i * 2, s < 0 ? s * 32768 : s * 32767, true);
  }
  return new Blob([buf], { type: "audio/wav" });
}
function App() {
  const [offline, setOffline] = useState(false),
    [completed, setCompleted] = useState(false);
  const [sid, setSid] = useState(""),
    [style, setStyle] = useState("en"),
    [reply, setReply] = useState(""),
    [pending, setPending] = useState(null),
    [typed, setTyped] = useState(""),
    [card, setCard] = useState(null),
    [busy, setBusy] = useState(false),
    [recording, setRecording] = useState(false),
    [error, setError] = useState(""),
    [done, setDone] = useState([]),
    [started, setStarted] = useState(false),
    [playing, setPlaying] = useState(false),
    [demo, setDemo] = useState(false),
    [stage, setStage] = useState(0),
    [more, setMore] = useState(false),
    [notice, setNotice] = useState(""),
    [transcripts, setTranscripts] = useState([]),
    [heard, setHeard] = useState(""),
    [clarifying, setClarifying] = useState(false),
    [followup, setFollowup] = useState(false);
  const rec = useRef(null),
    audio = useRef(null),
    last = useRef(null),
    file = useRef(null),
    sidRef = useRef(""),
    cache = useRef(new Map()),
    audioUrl = useRef("");
  const t = ui[style] || ui.en;
  async function newSession() {
    const h = await api("/health");
    setOffline(!(await h.json()).key_configured);
    const r = await post("/session", {});
    const s = (await r.json()).session;
    setSid(s);
    sidRef.current = s;
    return s;
  }
  useEffect(
    () => () => {
      audio.current?.pause();
      rec.current?.stream.getTracks().forEach((x) => x.stop());
      if (sidRef.current)
        fetch("/api/session/" + sidRef.current, {
          method: "DELETE",
          keepalive: true,
        });
    },
    [],
  );
  async function say(text, lang, s = sid) {
    if (!text || offline) return;
    audio.current?.pause();
    if (audioUrl.current) URL.revokeObjectURL(audioUrl.current);
    last.current = { text, lang };
    try {
      const key = lang + "|" + text;
      let blob = cache.current.get(key);
      if (!blob) {
        const r = await post("/speak", {
          session: s,
          text,
          language_code: lang,
        });
        blob = await r.blob();
        if (cache.current.size >= 30)
          cache.current.delete(cache.current.keys().next().value);
        cache.current.set(key, blob);
      }
      const url = URL.createObjectURL(blob);
      audioUrl.current = url;
      const a = new Audio(url);
      audio.current = a;
      a.onended = () => {
        setPlaying(false);
      };
      a.onerror = () => {
        setPlaying(false);
      };
      setPlaying(true);
      await a.play();
    } catch (e) {
      setPlaying(false);
      setError("Audio: " + e.message + " — use Listen again.");
    }
  }
  async function start() {
    setError("");
    setBusy(true);
    try {
      await newSession();
      setStarted(true);
      setReply("Tell us what happened.");
      setStage(0);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  function stageText(c, i) {
    return i === 0
      ? [c.meaning, c.evidence, c.unknown].filter(Boolean).join(" ")
      : i === 1
        ? c.steps.join(" ")
        : c.officer;
  }
  async function goStage(i) {
    if (!card || clarifying || i < 0 || i > 2) return;
    setStage(i);
    setFollowup(false);
    setBusy(true);
    try {
      await say(stageText(card, i), locales[style]);
    } finally {
      setBusy(false);
    }
  }
  function completeGuidance() {
    audio.current?.pause();
    setPlaying(false);
    setCompleted(true);
  }
  async function submit(text, kind = "speech", finish = false) {
    setBusy(true);
    setError("");
    try {
      const r = await post("/turn", { session: sid, text, kind, finish });
      const j = await r.json();
      setCompleted(false);
      setStyle(j.style);
      if (text) setHeard(j.safe_text ?? "");
      if (text)
        setTranscripts((old) => [
          ...old,
          { text: j.safe_text ?? "", kind, reply: j.reply },
        ]);
      const next = transitionCard(card, stage, done, j);
      setReply(j.reply);
      setCard(next.card);
      setStage(next.stage);
      setDone(next.checked);
      setClarifying(next.clarifying);
      setFollowup(next.followup);
      setPending(null);
      setTyped("");
      setMore(false);
      setNotice("");
      if (j.degraded)
        setError(
          "Local rule-based guidance. Voice unavailable without API access. Use typed input.",
        );
      else await say(next.spoken, j.language_code);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  async function record() {
    setError("");
    if (offline) {
      setError(
        "Voice recording is unavailable because no API key is configured. You can type your message or try a fictional demo.",
      );
      return;
    }
    audio.current?.pause();
    setPlaying(false);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const ctx = new AudioContext();
      await ctx.resume();
      const source = ctx.createMediaStreamSource(stream),
        proc = ctx.createScriptProcessor(4096, 1, 1),
        mute = ctx.createGain();
      mute.gain.value = 0;
      const chunks = [];
      proc.onaudioprocess = (e) =>
        chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
      source.connect(proc);
      proc.connect(mute);
      mute.connect(ctx.destination);
      const obj = { stream, ctx, source, proc, mute, chunks };
      rec.current = obj;
      obj.timer = setTimeout(() => stop(obj), 28000);
      setRecording(true);
    } catch (e) {
      setError(
        "Microphone unavailable. Allow microphone access or type/paste instead.",
      );
    }
  }
  async function stop(obj = rec.current) {
    if (!obj || rec.current !== obj) return;
    rec.current = null;
    clearTimeout(obj.timer);
    setRecording(false);
    obj.proc.disconnect();
    obj.source.disconnect();
    obj.mute.disconnect();
    obj.stream.getTracks().forEach((x) => x.stop());
    const clip = wav(obj.chunks, obj.ctx.sampleRate);
    await obj.ctx.close();
    setBusy(true);
    try {
      const r = await api("/transcribe/" + sid, { method: "POST", body: clip });
      const j = await r.json();
      setHeard(j.text);
      const command = j.text
        .toLowerCase()
        .replace(/[.!?,।]/g, "")
        .trim();
      if (
        !card &&
        !pending &&
        /^(repeat|repeat please|explain again|మళ్లీ చెప్పండి|మళ్ళీ చెప్పండి|फिर बताएं|दोबारा)$/.test(
          command,
        ) &&
        last.current
      ) {
        await say(last.current.text, last.current.lang);
        return;
      }
      if (card && !pending) {
        if (
          clarifying &&
          /^(repeat|repeat please|explain again|మళ్లీ చెప్పండి|మళ్ళీ చెప్పండి|మళ్ళీ|फिर बताएं|दोबारा|दोबारा बताइए)$/.test(
            command,
          )
        ) {
          await say(last.current.text, last.current.lang);
          return;
        }
        if (
          clarifying &&
          /^(next|back|previous|next step|previous step|తర్వాత|వెనక్కి|आगे|पीछे)$/.test(
            command,
          )
        ) {
          await say(last.current.text, last.current.lang);
          return;
        }
        if (
          /^(next|next step|next please|తర్వాత|తరువాత|నెక్స్ట్|next చెప్పండి|ఆ తర్వాత|आगे|अगला|आगे बताओ|आगे बताएं)$/.test(
            command,
          )
        ) {
          await goStage(Math.min(2, stage + 1));
          return;
        }
        if (
          /^(back|previous|previous step|వెనక్కి|వెనక్కి వెళ్ళండి|पीछे|पिछला)$/.test(
            command,
          )
        ) {
          await goStage(Math.max(0, stage - 1));
          return;
        }
        if (
          /^(repeat|repeat please|explain again|మళ్లీ చెప్పండి|మళ్ళీ చెప్పండి|మళ్ళీ|फिर बताएं|दोबारा|दोबारा बताइए)$/.test(
            command,
          )
        ) {
          await say(
            followup ? last.current.text : stageText(card, stage),
            locales[style],
          );
          return;
        }
      }
      setPending(null);
      await submit(j.text, "speech");
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  async function upload(e) {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (!f) return;
    if (
      !confirm(
        "Crop or hide personal IDs, full addresses and phone numbers before uploading. Continue?",
      )
    )
      return;
    setBusy(true);
    setError("");
    try {
      const r = await api("/ocr/" + sid, { method: "POST", body: f });
      const j = await r.json();
      setPending({ text: j.text, kind: "notice" });
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  async function reset() {
    setCompleted(false);
    audio.current?.pause();
    setPlaying(false);
    if (sid) await api("/session/" + sid, { method: "DELETE" }).catch(() => {});
    sidRef.current = "";
    setSid("");
    setStarted(false);
    setStyle("en");
    setReply("");
    setCard(null);
    setPending(null);
    setTyped("");
    setError("");
    setDemo(false);
    setDone([]);
    setStage(0);
    setClarifying(false);
    setFollowup(false);
    setMore(false);
    setNotice("");
    setTranscripts([]);
    setHeard("");
    cache.current.clear();
    last.current = null;
  }
  return (
    <div className="shell">
      <header>
        <div className="brand">
          <span className="mark">↗</span>
          <div>
            <strong>After the Status</strong>
            <small>FROM RESPONSE TO ACTION</small>
          </div>
        </div>
        {started && (
          <button
            className="quiet"
            onClick={reset}
            disabled={busy || recording}
          >
            {t[9]}
          </button>
        )}
      </header>
      <main>
        {!started ? (
          <>
            <section className="hero">
              <span className="eyebrow">VOICE-FIRST CIVIC GUIDANCE</span>
              <h1>
                A status isn't
                <br />
                the whole story.
              </h1>
              <p>
                Understand what happened to your application, and know what to
                do next — in the language you speak.
              </p>
              <button
                className="primary hero-btn"
                onClick={start}
                disabled={busy}
              >
                🎙 {t[0]} <span>→</span>
              </button>
              <p className="languages">
                తెలుగు · हिन्दी · English · Mixed languages
              </p>
            </section>
            <section className="how">
              <h2>How it helps</h2>
              <div className="tiles">
                <article>
                  <b>01 / Speak</b>
                  <p>Tell us what happened, naturally.</p>
                </article>
                <article>
                  <b>02 / Understand</b>
                  <p>We ask only what is needed.</p>
                </article>
                <article>
                  <b>03 / Act</b>
                  <p>Hear safe steps and get an action card.</p>
                </article>
              </div>
            </section>
          </>
        ) : (
          <>
            <section className="workspace v2">
              <div className="section-head">
                <span className="eyebrow">
                  {card ? "YOUR NEXT STEPS" : "YOUR CASE"}
                </span>
                <span className="pill">{style.toUpperCase()} · AUTO</span>
              </div>
              {card ? (
                <>
                  <h1>{t[11]}</h1>
                  <div
                    className="stage-progress"
                    aria-label={`Step ${stage + 1} of 3`}
                  >
                    {[0, 1, 2].map((i) => (
                      <span key={i} className={i <= stage ? "filled" : ""} />
                    ))}
                  </div>
                  <section className="action stage-card">
                    <div className="section-head">
                      <small>{stage + 1} / 3</small>
                      {demo && <span className="pill">FICTIONAL DEMO</span>}
                    </div>
                    <div className="stage-symbol">
                      {["◎", "✓", "↗"][stage]}
                    </div>
                    <h2>{card.labels[[0, 2, 3][stage]]}</h2>
                    {clarifying ? (
                      <p className="unclear">
                        {
                          {
                            en: "Updating your guidance. Answer the question below.",
                            te: "మీ తర్వాతి సూచనలు మార్చడానికి కింద ఉన్న ప్రశ్నకు జవాబు చెప్పండి.",
                            hi: "आगे के कदम तय करने के लिए नीचे दिए सवाल का जवाब दें।",
                            "te-en":
                              "Next steps update చేయడానికి కింద ఉన్న question కి answer చెప్పండి.",
                            "hi-en":
                              "Next steps update करने के लिए नीचे के सवाल का जवाब दें।",
                            "te-hi": "కింద ఉన్న ప్రశ్నకు జవాబు చెప్పండి।",
                            "te-hi-en":
                              "Next steps update చేయడానికి కింద ఉన్న question కి answer చెప్పండి.",
                          }[style]
                        }
                      </p>
                    ) : stage === 0 ? (
                      <>
                        <p>{card.meaning}</p>
                        {card.evidence && (
                          <blockquote>{card.evidence}</blockquote>
                        )}
                        <p className="unclear">{card.unknown}</p>
                      </>
                    ) : stage === 1 ? (
                      <div className="step-list">
                        {card.steps.map((step, i) => (
                          <label className="task" key={i}>
                            <input
                              type="checkbox"
                              checked={done.includes(step)}
                              onChange={() =>
                                setDone((old) =>
                                  old.includes(step)
                                    ? old.filter((x) => x !== step)
                                    : [...old, step],
                                )
                              }
                            />
                            <span>{step}</span>
                          </label>
                        ))}
                      </div>
                    ) : (
                      <>
                        <p>{card.officer}</p>
                        {card.needs_officer && (
                          <button
                            className="outline"
                            onClick={() =>
                              navigator.clipboard
                                .writeText(card.officer)
                                .then(() => setNotice(t[5]))
                                .catch(() => setError("Copy unavailable"))
                            }
                          >
                            {t[12]}
                          </button>
                        )}
                        {notice && <small role="status">{notice}</small>}
                      </>
                    )}
                    <>
                      {!clarifying &&
                        stage === 1 &&
                        card.sources?.length > 0 && (
                          <details className="source-links">
                            <summary>Official references · AP pilot</summary>
                            {card.sources.map((src) => (
                              <p key={src.url}>
                                <a
                                  href={src.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                >
                                  {src.label}
                                </a>
                              </p>
                            ))}
                          </details>
                        )}
                    </>
                    <button
                      className="quiet replay"
                      disabled={offline || busy || recording}
                      onClick={() =>
                        clarifying
                          ? say(last.current.text, last.current.lang)
                          : say(stageText(card, stage), locales[style])
                      }
                    >
                      ◖)) {t[7]}
                    </button>
                  </section>
                  <div className="stage-nav">
                    <button
                      className="outline"
                      disabled={stage === 0 || busy || recording || clarifying}
                      onClick={() => goStage(stage - 1)}
                    >
                      ← {extra[style][0]}
                    </button>
                    <button
                      className="primary"
                      disabled={busy || recording || clarifying}
                      onClick={() =>
                        stage === 2 ? completeGuidance() : goStage(stage + 1)
                      }
                    >
                      {stage === 2
                        ? completed
                          ? "Completed ✓"
                          : "Done ✓"
                        : extra[style][1] + " →"}
                    </button>
                  </div>
                  {completed && stage === 2 && (
                    <p role="status">
                      Guidance complete. Your action card remains available.
                    </p>
                  )}
                </>
              ) : (
                <h1>{t[10]}</h1>
              )}
              <div className={"voice-panel " + (card ? "compact" : "")}>
                <div
                  className={"orb " + (recording || playing ? "active" : "")}
                >
                  <span>{recording ? "●" : playing ? "◖))" : "🎙"}</span>
                </div>
                <small className="voice-state">
                  {offline
                    ? "Offline mode — use typed input"
                    : recording
                      ? t[14]
                      : busy
                        ? extra[style][3]
                        : playing
                          ? extra[style][4]
                          : extra[style][5]}
                </small>
                {(!card || followup) && <p aria-live="polite">{reply}</p>}
                {!card && !last.current && (
                  <p className="intro-languages">
                    మీ application గురించి చెప్పండి · अपना application बताएं
                  </p>
                )}
                <div className="controls">
                  <button
                    className="primary"
                    disabled={busy && !recording}
                    onClick={recording ? () => stop() : record}
                  >
                    {recording ? t[2] : t[1]}
                  </button>
                  {(!card || followup) && last.current && (
                    <button
                      className="outline"
                      disabled={busy || recording}
                      onClick={() => say(last.current.text, last.current.lang)}
                    >
                      {t[7]}
                    </button>
                  )}
                </div>
                {card && !offline && <small>{extra[style][6]}</small>}
              </div>
              {heard && (
                <section className="transcript-v3">
                  <small>
                    {
                      {
                        en: "You said",
                        te: "మీరు చెప్పింది",
                        hi: "आपने कहा",
                        "te-en": "మీరు చెప్పింది",
                        "hi-en": "आपने कहा",
                        "te-hi": "మీరు చెప్పింది",
                        "te-hi-en": "మీరు చెప్పింది",
                      }[style]
                    }
                  </small>
                  <p>{heard}</p>
                  <details>
                    <summary>
                      {
                        {
                          en: "Earlier conversation",
                          te: "ముందు మాట్లాడింది",
                          hi: "पहले की बातचीत",
                          "te-en": "Earlier conversation",
                          "hi-en": "Earlier conversation",
                          "te-hi": "ముందు మాట్లాడింది",
                          "te-hi-en": "Earlier conversation",
                        }[style]
                      }
                    </summary>
                    {transcripts.map((item, i) => (
                      <div key={i}>
                        <p>{item.text}</p>
                        <small>{item.reply}</small>
                      </div>
                    ))}
                  </details>
                </section>
              )}
              {pending && (
                <section className="confirm">
                  <h2>{extra[style][9]}</h2>
                  <textarea
                    aria-label="Review notice text"
                    value={pending.text}
                    onChange={(e) =>
                      setPending({ ...pending, text: e.target.value })
                    }
                  />
                  <div className="controls">
                    <button
                      className="primary"
                      disabled={busy || recording}
                      onClick={() => submit(pending.text, pending.kind)}
                    >
                      {t[5]}
                    </button>
                    <button
                      className="outline"
                      disabled={busy || recording}
                      onClick={() => {
                        setPending(null);
                        setReply(t[6]);
                      }}
                    >
                      {t[6]}
                    </button>
                  </div>
                </section>
              )}
              {error && (
                <div role="alert" className="error">
                  {error}
                </div>
              )}
              <button
                className="quiet more-toggle"
                onClick={() => setMore((v) => !v)}
                aria-expanded={more}
              >
                {more ? "−" : "+"} {t[3]} / {t[4]}
              </button>
              {more && (
                <section className="evidence">
                  <textarea
                    value={typed}
                    onChange={(e) => setTyped(e.target.value)}
                    placeholder={extra[style][8]}
                  />
                  <div className="controls">
                    <button
                      className="outline"
                      disabled={!typed.trim() || busy || recording}
                      onClick={() => {
                        setPending({ text: typed, kind: "notice" });
                        setTyped("");
                      }}
                    >
                      {extra[style][9]}
                    </button>
                    <button
                      className="outline"
                      disabled={!typed.trim() || busy || recording}
                      onClick={() => submit(typed, "text")}
                    >
                      {extra[style][10]}
                    </button>
                    <button
                      className="outline"
                      disabled={busy || recording}
                      onClick={() => file.current.click()}
                    >
                      {t[4]}
                    </button>
                    <input
                      ref={file}
                      type="file"
                      accept="image/png,image/jpeg"
                      hidden
                      onChange={upload}
                    />
                  </div>
                </section>
              )}
              {(!card || clarifying) && (last.current || heard) && !pending && (
                <button
                  className="quiet finish-button"
                  disabled={busy || recording}
                  onClick={() => submit("", "text", true)}
                >
                  {t[8]}
                </button>
              )}
              {!card && (
                <details>
                  <summary>{extra[style][11]}</summary>
                  <button
                    className="outline"
                    disabled={busy || recording}
                    onClick={() => {
                      setDemo(true);
                      submit(
                        "My Andhra Pradesh income certificate application says address deficient.",
                        "text",
                      );
                    }}
                  >
                    Income certificate — address deficient
                  </button>
                  <button
                    className="outline"
                    disabled={busy || recording}
                    onClick={() => {
                      setDemo(true);
                      setPending({
                        kind: "notice",
                        text: "Residence certificate — returned for clarification. The address entered in your application does not match the address on your supporting document. Please provide clarification.",
                      });
                    }}
                  >
                    Residence certificate — address mismatch
                  </button>
                  <button
                    className="outline"
                    disabled={busy || recording}
                    onClick={() => {
                      setDemo(true);
                      submit(
                        "My Andhra Pradesh post-matric scholarship says bank verification failed.",
                        "text",
                      );
                    }}
                  >
                    Scholarship — bank verification failed
                  </button>
                </details>
              )}
            </section>
          </>
        )}
        {!started && error && (
          <div role="alert" className="error">
            {error}
          </div>
        )}
      </main>
      <footer>
        Andhra Pradesh pilot · Independent prototype · No government access · Do
        not share Aadhaar, OTPs, passwords or full addresses. Do not speak or
        upload personal identifiers. Raw voice is sent to Sarvam AI for
        transcription; text masking is best-effort. Session data is temporary.
      </footer>
    </div>
  );
}
createRoot(document.getElementById("root")).render(<App />);
