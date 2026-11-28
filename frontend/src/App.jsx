import remarkGfm from "remark-gfm";
import ReactMarkdown from "react-markdown";
import React, { useEffect, useRef, useState } from "react";
import "./App.css";

const BACKEND = "http://127.0.0.1:8000";


const LANGUAGES = {
  en: "English",
  te: "తెలుగు",
  hi: "हिन्दी",
  ta: "தமிழ்",
  ja: "日本語",
  ko: "한국어",
  zh: "中文",
  de: "Deutsch",
  fr: "Français",
  es: "Español",
  ar: "العربية",
  ru: "Русский",
  pt: "Português",
  it: "Italiano",
  bn: "বাংলা",
  mr: "मराठी",
  gu: "ગુજરાતી",
  kn: "ಕನ್ನಡ",
  ml: "മലയാളം",
  pa: "ਪੰਜਾਬੀ",
  ur: "اردو"
};


const Icon = ({ type }) => {
  const common = {
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: "1.7",
    strokeLinecap: "round",
    strokeLinejoin: "round"
  };

  if (type === "mic") {
    return (
      <svg {...common}>
        <rect x="8" y="3" width="8" height="12" rx="4" />
        <path d="M5 11a7 7 0 0 0 14 0" />
        <path d="M12 18v3M9 21h6" />
      </svg>
    );
  }

  if (type === "send") {
    return (
      <svg {...common}>
        <path d="M3 11.5 21 3l-6.5 18-3.7-7.8L3 11.5Z" />
        <path d="M10.8 13.2 21 3" />
      </svg>
    );
  }

  if (type === "globe") {
    return (
      <svg {...common}>
        <circle cx="12" cy="12" r="9" />
        <path d="M3 12h18" />
        <path d="M12 3c2.6 2.6 2.6 15.4 0 18" />
        <path d="M12 3c-2.6 2.6-2.6 15.4 0 18" />
      </svg>
    );
  }

  if (type === "camera") {
    return (
      <svg {...common}>
        <path d="M4 7h3l1.5-2h7L17 7h3v11H4V7Z" />
        <circle cx="12" cy="12.5" r="3.2" />
      </svg>
    );
  }

  if (type === "screen") {
    return (
      <svg {...common}>
        <rect x="3" y="4" width="18" height="13" rx="1.5" />
        <path d="M8 21h8M12 17v4" />
      </svg>
    );
  }

  if (type === "image") {
    return (
      <svg {...common}>
        <rect x="3" y="4" width="18" height="16" rx="2" />
        <circle cx="8.5" cy="9" r="1.5" />
        <path d="m4.5 18 5-5 3.2 3.2 2.2-2.2 4.6 4" />
      </svg>
    );
  }

  if (type === "ocr") {
    return (
      <svg {...common}>
        <path d="M4 7V5a1 1 0 0 1 1-1h2" />
        <path d="M20 7V5a1 1 0 0 0-1-1h-2" />
        <path d="M4 17v2a1 1 0 0 0 1 1h2" />
        <path d="M20 17v2a1 1 0 0 1-1 1h-2" />
        <path d="M8 15h8" />
        <path d="M9 12h6" />
        <path d="M10 9h4" />
      </svg>
    );
  }

  return (
    <svg {...common}>
      <path d="M2 12h3M7 8v8M12 4v16M17 7v10M22 12h-3" />
    </svg>
  );
};
//==========================
function LumaLogin({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [remember, setRemember] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!email.trim() || !password.trim()) {
      setError("Please enter your email address and password.");
      return;
    }

    // Temporary frontend preview.
    // Real account authentication will be connected separately.
    onLogin();
  };

  return (
    <main className="luma-login">
      <div className="luma-login-overlay" />

      <section className="luma-login-brand">
        <div className="luma-login-logo">
          <svg viewBox="0 0 24 24" fill="none">
            <path
              d="M13 2 4 13h7l-1 9 10-13h-7l0-7Z"
              stroke="white"
              strokeWidth="2"
              strokeLinejoin="round"
            />
          </svg>
        </div>

        <h1>LUMA AI</h1>

        <h3>Your Intelligent AI Companion</h3>

        <p>
          Experience intelligent conversations, advanced AI tools,
          voice interaction and a smarter way to work.
        </p>

        <div className="luma-login-features">
          <div>
            <span>▣</span>
            <p>AI Powered</p>
          </div>
          <div>
            <span>⬡</span>
            <p>Secure</p>
          </div>
          <div>
            <span>⌘</span>
            <p>Smart Control</p>
          </div>
        </div>
      </section>

      <section className="luma-login-side">
        <form className="luma-login-card" onSubmit={handleSubmit}>
          <div className="luma-login-fields">
            <label>Email Address</label>

            <div className="luma-login-input">
              <span>✉</span>
              <input
                type="email"
                placeholder="Enter your email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="email"
                required
              />
            </div>

            <label>Password</label>

            <div className="luma-login-input">
              <span>▣</span>
              <input
                type={showPassword ? "text" : "password"}
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="current-password"
                required
              />

              <button
                type="button"
                className="luma-password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                aria-label="Toggle password visibility"
              >
                {showPassword ? "◉" : "◎"}
              </button>
            </div>
          </div>

          <div className="luma-login-options">
            <label>
              <input
                type="checkbox"
                checked={remember}
                onChange={(e) => setRemember(e.target.checked)}
              />
              Remember me
            </label>

            <button
              type="button"
              onClick={() =>
                setError("Password recovery will be available after authentication is configured.")
              }
            >
              Forgot password?
            </button>
          </div>

          {error && <div className="luma-login-error">{error}</div>}

          <button className="luma-login-submit" type="submit">
            Sign In <span>→</span>
          </button>

          <div className="luma-login-divider">
            <span>or continue with</span>
          </div>

          <div className="luma-login-social">
            <button
              type="button"
              onClick={() => setError("Google sign-in requires authentication setup.")}
            >
              <b>G</b> Google
            </button>

            <button
              type="button"
              onClick={() => setError("GitHub sign-in requires authentication setup.")}
            >
              <b>◉</b> GitHub
            </button>
          </div>
        </form>

        <p className="luma-login-contact">
          Don't have an account? <span>Contact Administrator</span>
        </p>
      </section>
    </main>
  );
}
//=========================
function App() {
  const [showAssistant, setShowAssistant] = useState(false);
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState(
    "Hello! How can I help you today?"
  );

  const [generatedImage, setGeneratedImage] = useState("");

  const [languageCode, setLanguageCode] = useState("en");
  const [languageName, setLanguageName] = useState("English");

  const [listening, setListening] = useState(false);
  const [thinking, setThinking] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  

  // =========================================================
  // STAGE 11 â€” VISION STATE
  // =========================================================

  const [visionBusy, setVisionBusy] = useState(false);
  const [visionMode, setVisionMode] = useState("");

  // =========================================================
  // LUMA TOOLS MENU
  // =========================================================

  const [toolsOpen, setToolsOpen] = useState(false);
  const [activeTool, setActiveTool] = useState("");
  const [toolBusy, setToolBusy] = useState(false);
  const [toolOutput, setToolOutput] = useState("");
  const [toolStatus, setToolStatus] = useState("");
  const [browserUrl, setBrowserUrl] = useState("");
  const [browserInstruction, setBrowserInstruction] = useState("Summarize the page and identify key points");
  const [codingLanguage, setCodingLanguage] = useState("python");
  const [codingRequest, setCodingRequest] = useState("");
  const [codingSource, setCodingSource] = useState("");
  const [tutorProblem, setTutorProblem] = useState("");
  const [documentPath, setDocumentPath] = useState("");
  const [documentQuestion, setDocumentQuestion] = useState("Summarize this document");
  const [routeTask, setRouteTask] = useState("");
  const [windowsAction, setWindowsAction] = useState("volume_up");
  const [windowsTarget, setWindowsTarget] = useState("notepad");
  const [windowsConfirmed, setWindowsConfirmed] = useState(false);

  const [error, setError] = useState("");

  const recorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);

  const audioRef = useRef(null);
  const imageInputRef = useRef(null);

  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;

    return () => {
      mountedRef.current = false;
      stopRecording();
      stopAudio();
    };
  }, []);

  const setDetectedLanguage = (code, name) => {
    const c = (code || "en")
      .toLowerCase()
      .split("-")[0];

    setLanguageCode(c);

    setLanguageName(
      name || LANGUAGES[c] || "English"
    );
  };

  // =========================================================
  // AUDIO
  // =========================================================

  const stopAudio = () => {
    try {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.src = "";
      }
    } catch {}

    audioRef.current = null;
    setSpeaking(false);
  };

  const stopRecording = () => {
    try {
      if (
        recorderRef.current &&
        recorderRef.current.state !== "inactive"
      ) {
        recorderRef.current.stop();
      }
    } catch {}

    recorderRef.current = null;

    if (streamRef.current) {
      streamRef.current
        .getTracks()
        .forEach(track => track.stop());
    }

    streamRef.current = null;
    setListening(false);
  };

  // =========================================================
  // LUMA TEXT-TO-SPEECH
  // =========================================================

  const speak = async (
    text,
    code = languageCode
  ) => {
    if (!text) return;

    try {
      stopRecording();
      stopAudio();

      setSpeaking(true);

      const r = await fetch(
        `${BACKEND}/speak`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            message: text,
            language: code || "en"
          })
        }
      );

      const data = await r.json();

      if (!r.ok || data.success === false) {
        throw new Error(
          data.error ||
            data.detail ||
            `TTS ${r.status}`
        );
      }

      if (!data.audio) {
        throw new Error(
          data.error || "No audio returned"
        );
      }

      const audio = new Audio(
        `${BACKEND}/audio/${encodeURIComponent(
          data.audio
        )}`
      );

      audioRef.current = audio;

      audio.onended = () => {
        if (!mountedRef.current) return;

        setSpeaking(false);
      };

      audio.onerror = () => {
        if (!mountedRef.current) return;

        setSpeaking(false);

        setError(
          "LUMA voice playback failed. Check the audio output device and try again."
        );
      };

      await audio.play();

    } catch (e) {
      console.error(e);

      if (mountedRef.current) {
        setSpeaking(false);

        setError(
          e.message ||
            "LUMA could not speak the response."
        );
      }
    }
  };

  // =========================================================
  // NORMAL CHAT
  // =========================================================

  const sendMessage = async (
    custom = null
  ) => {
    const text =
      custom !== null
        ? custom.trim()
        : message.trim();

    if (
      !text ||
      thinking ||
      speaking ||
      visionBusy
    ) {
      return;
    }

    setError("");
    setThinking(true);

    // Route explicit image-generation requests to local ComfyUI.
    const imagePrompt = text
      .replace(/^\s*(?:luma[,\s]*)?(?:please\s+)?(?:generate|create|make|draw)\s+(?:an?\s+)?(?:image|picture|photo|illustration)\s+(?:of\s+)?/i, "")
      .replace(/^\s*(?:luma[,\s]*)?(?:generate|create|make|draw)\s+(?:an?\s+)?image\s*[:,]?\s*/i, "")
      .trim();
    const isImageRequest = /\b(generate|create|make|draw)\b/i.test(text)
      && /\b(image|picture|photo|illustration|artwork)\b/i.test(text);

    if (isImageRequest) {
      try {
        setGeneratedImage("");
        const imageResponse = await fetch(`${BACKEND}/generate-image`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ prompt: imagePrompt || text })
        });
        const imageData = await imageResponse.json();
        if (!imageResponse.ok) {
          throw new Error(imageData.detail || `Image generation failed (${imageResponse.status})`);
        }
        setGeneratedImage(imageData.image_url || "");
        setResponse("I've generated your image. You can view it below.");
        setMessage("");
        setThinking(false);
        return;
      } catch (imageError) {
        console.error("LUMA image generation:", imageError);
        setError(imageError.message || "LUMA could not generate the image.");
        setThinking(false);
        return;
      }
    }

    try {
      const r = await fetch(
        `${BACKEND}/chat`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            message: text,
            language: languageCode
          })
        }
      );

      if (!r.ok) {
        throw new Error(`Chat ${r.status}`);
      }

      const data = await r.json();

      const reply =
        data.response ||
        "I couldn't generate a response.";

      setResponse(reply);
      setMessage("");

      setDetectedLanguage(
        data.language || languageCode,
        data.language_name
      );

      setThinking(false);

      await speak(
        reply,
        data.language || languageCode
      );

    } catch (e) {
      console.error(e);

      setThinking(false);

      setError(
        "Unable to connect to LUMA."
      );
    }
  };

  // =========================================================
  // VOICE â†’ WHISPER â†’ CHAT â†’ TTS
  // =========================================================

  const processAudio = async blob => {
    if (!blob?.size) {
      setThinking(false);
      return;
    }

    setThinking(true);
    setError("");

    try {
      const fd = new FormData();

      fd.append(
        "file",
        blob,
        `luma-voice.${
          blob.type.includes("ogg")
            ? "ogg"
            : "webm"
        }`
      );

      const tr = await fetch(
        `${BACKEND}/transcribe`,
        {
          method: "POST",
          body: fd
        }
      );

      if (!tr.ok) {
        throw new Error(
          `Transcribe ${tr.status}`
        );
      }

      const td = await tr.json();

      const text =
        td.text?.trim() || "";

      setDetectedLanguage(
        td.language || "en",
        td.language_name
      );

      if (!text) {
        setThinking(false);
        return;
      }

      setMessage(text);

      const cr = await fetch(
        `${BACKEND}/chat`,
        {
          method: "POST",
          headers: {
            "Content-Type":
              "application/json"
          },
          body: JSON.stringify({
            message: text,
            language:
              td.language ||
              languageCode
          })
        }
      );

      if (!cr.ok) {
        throw new Error(
          `Chat ${cr.status}`
        );
      }

      const cd = await cr.json();

      const reply =
        cd.response ||
        "I couldn't generate a response.";

      setResponse(reply);
      setMessage("");

      setDetectedLanguage(
        cd.language ||
          td.language ||
          languageCode,
        cd.language_name ||
          td.language_name
      );

      setThinking(false);

      await speak(
        reply,
        cd.language ||
          td.language ||
          languageCode
      );

    } catch (e) {
      console.error(e);

      setThinking(false);

      setError(
        "LUMA could not process your voice."
      );
    }
  };

  // =========================================================
  // MICROPHONE
  // =========================================================

  const startListening = async () => {
    if (
      listening ||
      thinking ||
      speaking ||
      visionBusy
    ) {
      return;
    }

    if (
      !navigator.mediaDevices?.getUserMedia
    ) {
      setError(
        "Microphone access is not available."
      );
      return;
    }

    setError("");

    try {
      stopAudio();

      const stream =
        await navigator.mediaDevices.getUserMedia(
          {
            audio: {
              echoCancellation: true,
              noiseSuppression: true,
              autoGainControl: true,
              channelCount: 1
            }
          }
        );

      streamRef.current = stream;

      const types = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/ogg;codecs=opus"
      ];

      const mime =
        types.find(
          type =>
            MediaRecorder.isTypeSupported?.(
              type
            )
        ) || "";

      const recorder = mime
        ? new MediaRecorder(stream, {
            mimeType: mime
          })
        : new MediaRecorder(stream);

      recorderRef.current = recorder;
      chunksRef.current = [];

      setListening(true);

      recorder.ondataavailable = event => {
        if (event.data?.size) {
          chunksRef.current.push(
            event.data
          );
        }
      };

      recorder.onerror = () => {
        setListening(false);

        setError(
          "Microphone recording failed."
        );
      };

      recorder.onstop = async () => {
        setListening(false);

        stream
          .getTracks()
          .forEach(track =>
            track.stop()
          );

        streamRef.current = null;

        const blob = new Blob(
          chunksRef.current,
          {
            type:
              recorder.mimeType ||
              mime ||
              "audio/webm"
          }
        );

        chunksRef.current = [];

        await processAudio(blob);
      };

      recorder.start(250);

    } catch (e) {
      console.error(e);

      setListening(false);

      if (
        e.name === "NotAllowedError"
      ) {
        setError(
          "Microphone permission was denied."
        );
      } else if (
        e.name === "NotFoundError"
      ) {
        setError(
          "No microphone was found."
        );
      } else {
        setError(
          "Unable to access the microphone."
        );
      }
    }
  };

  const toggleMic = () => {
    if (
      thinking ||
      speaking ||
      visionBusy
    ) {
      return;
    }

    if (listening) {
      stopRecording();
    } else {
      startListening();
    }
  };

  // =========================================================
  // STAGE 11 â€” VISION
  // =========================================================

  const runVisionEndpoint = async (
    mode,
    endpoint,
    loadingText
  ) => {
    if (
      visionBusy ||
      thinking ||
      speaking ||
      listening
    ) {
      return;
    }

    setError("");
    setVisionBusy(true);
    setVisionMode(mode);

    setResponse(loadingText);

    try {
      const r = await fetch(
        `${BACKEND}${endpoint}`,
        {
          method: "POST"
        }
      );

      if (!r.ok) {
        let detail =
          `Vision ${r.status}`;

        try {
          const errorData =
            await r.json();

          detail =
            errorData.detail ||
            detail;
        } catch {}

        throw new Error(detail);
      }

      const data =
        await r.json();

      if (data.success === false) {
        throw new Error(
          data.error ||
            "Vision analysis failed."
        );
      }

      const reply =
        data.response ||
        data.description ||
        data.text ||
        "I could not analyze the image.";

      setResponse(reply);

      if (
        data.language ||
        data.language_name
      ) {
        setDetectedLanguage(
          data.language ||
            languageCode,
          data.language_name
        );
      }

      setVisionBusy(false);
      setVisionMode("");

      await speak(
        reply,
        data.language ||
          languageCode
      );

    } catch (e) {
      console.error(e);

      setVisionBusy(false);
      setVisionMode("");

      setResponse(
        "LUMA Vision could not complete the analysis."
      );

      setError(
        e.message ||
          "Vision analysis failed. Check the LUMA Vision model and backend."
      );
    }
  };

  // =========================================================
  // SCREEN
  // =========================================================

  const analyzeScreen = () => {
    runVisionEndpoint(
      "SCREEN",
      "/vision/analyze-screen",
      "LUMA Vision is analyzing your screen..."
    );
  };

  // =========================================================
  // CAMERA
  // =========================================================

  const analyzeCamera = () => {
    runVisionEndpoint(
      "CAMERA",
      "/vision/analyze-camera",
      "LUMA Vision is looking through the camera..."
    );
  };

  // =========================================================
  // IMAGE UPLOAD
  // =========================================================

  const analyzeUploadedImage =
    async file => {
      if (
        !file ||
        visionBusy ||
        thinking ||
        speaking ||
        listening
      ) {
        return;
      }

      setError("");
      setVisionBusy(true);
      setVisionMode("IMAGE");

      setResponse(
        "LUMA Vision is analyzing the selected image..."
      );

      try {
        const fd =
          new FormData();

        fd.append(
          "file",
          file
        );

        const r = await fetch(
          `${BACKEND}/vision/analyze`,
          {
            method: "POST",
            body: fd
          }
        );

        if (!r.ok) {
          let detail =
            `Vision ${r.status}`;

          try {
            const errorData =
              await r.json();

            detail =
              errorData.detail ||
              detail;
          } catch {}

          throw new Error(detail);
        }

        const data =
          await r.json();

        const reply =
          data.response ||
          data.description ||
          data.text ||
          "I could not analyze that image.";

        setResponse(reply);

        setVisionBusy(false);
        setVisionMode("");

        await speak(
          reply,
          languageCode
        );

      } catch (e) {
        console.error(e);

        setVisionBusy(false);
        setVisionMode("");

        setResponse(
          "LUMA Vision could not analyze that image."
        );

        setError(
          e.message ||
            "Image analysis failed. Check the vision model and backend."
        );
      } finally {
        if (
          imageInputRef.current
        ) {
          imageInputRef.current.value =
            "";
        }
      }
    };

  // =========================================================
  // OCR
  // =========================================================

  const runOCR = async file => {
    if (
      !file ||
      visionBusy ||
      thinking ||
      speaking ||
      listening
    ) {
      return;
    }

    setError("");
    setVisionBusy(true);
    setVisionMode("OCR");

    setResponse(
      "LUMA Vision is reading text from the image..."
    );

    try {
      const fd =
        new FormData();

      fd.append(
        "file",
        file
      );

      const r = await fetch(
        `${BACKEND}/vision/ocr`,
        {
          method: "POST",
          body: fd
        }
      );

      if (!r.ok) {
        let detail =
          `OCR ${r.status}`;

        try {
          const errorData =
            await r.json();

          detail =
            errorData.detail ||
            detail;
        } catch {}

        throw new Error(detail);
      }

      const data =
        await r.json();

      const reply =
        data.response ||
        data.text ||
        data.ocr ||
        "No readable text was detected.";

      setResponse(reply);

      setVisionBusy(false);
      setVisionMode("");

      await speak(
        reply,
        languageCode
      );

    } catch (e) {
      console.error(e);

      setVisionBusy(false);
      setVisionMode("");

      setResponse(
        "LUMA Vision could not read the image text."
      );

      setError(
        e.message ||
          "OCR failed. Check the vision model and backend."
      );
    } finally {
      if (
        imageInputRef.current
      ) {
        imageInputRef.current.value =
          "";
      }
    }
  };

  // =========================================================
  // IMAGE PICKER
  // =========================================================

  const chooseImage = action => {
    if (
      visionBusy ||
      thinking ||
      speaking ||
      listening ||
      !imageInputRef.current
    ) {
      return;
    }

    imageInputRef.current.dataset.action =
      action;

    imageInputRef.current.click();
  };

  const handleImageSelected =
    async event => {
      const file =
        event.target.files?.[0];

      const action =
        event.target.dataset.action ||
        "analyze";

      if (!file) {
        return;
      }

      if (action === "ocr") {
        await runOCR(file);
      } else {
        await analyzeUploadedImage(
          file
        );
      }
    };

  // =========================================================
  // STAGES 5, 12-18 â€” TOOL AND AGENT API CONNECTIONS
  // =========================================================

  const requestJson = async (endpoint, options = {}) => {
    const response = await fetch(`${BACKEND}${endpoint}`, {
      ...options,
      headers: {
        ...(options.body && !(options.body instanceof FormData)
          ? { "Content-Type": "application/json" }
          : {}),
        ...(options.headers || {})
      }
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || data.message || `Request failed (${response.status})`);
    }
    return data;
  };

  const showTool = (name) => {
    setActiveTool(name);
    setToolOutput("");
    setToolStatus("");
    setError("");
    setToolsOpen(false);
  };

  const runAgent = async (endpoint, payload, label) => {
    if (toolBusy || thinking || speaking || visionBusy || listening) return;
    setToolBusy(true);
    setToolStatus(`${label} running`);
    setToolOutput("");
    setError("");
    try {
      const data = await requestJson(endpoint, {
        method: "POST",
        body: JSON.stringify(payload)
      });
      const text = data.answer || data.result || data.explanation || data.message ||
        (data.results ? JSON.stringify(data.results, null, 2) : JSON.stringify(data, null, 2));
      setToolOutput(typeof text === "string" ? text : JSON.stringify(text, null, 2));
      setToolStatus(`${label} complete`);
    } catch (e) {
      setToolStatus("Tool failed");
      setToolOutput("");
      setError(e.message || `${label} failed. Check the backend.`);
    } finally {
      setToolBusy(false);
    }
  };

  const runBrowserAgent = () => runAgent("/agents/browser", {
    url: browserUrl.trim(), instruction: browserInstruction.trim() || "Summarize the visible page"
  }, "Browser agent");

  const runCodingAgent = () => runAgent("/agents/coding", {
    request: codingRequest.trim(), language: codingLanguage, code: codingSource
  }, "Coding assistant");

  const runTutorAgent = () => runAgent("/agents/tutor", {
    problem: tutorProblem.trim()
  }, "AI tutor");

  const runDocumentAgent = () => runAgent("/agents/document", {
    path: documentPath.trim(), question: documentQuestion.trim() || "Summarize this document"
  }, "Document analysis");

  const runRouterAgent = () => runAgent("/agents/route", {
    task: routeTask.trim(), allow_system_actions: false, confirmation: ""
  }, "Multi-agent router");

  const runWindowsAction = async () => {
    if (!windowsConfirmed) {
      setError("Review the Windows action and tick the confirmation checkbox first.");
      return;
    }
    const action = { action: windowsAction };
    if (["open_app", "open_folder"].includes(windowsAction)) action.target = windowsTarget.trim();
    await runAgent("/agents/windows-automation", {
      actions: [action], confirmation: "I CONFIRM LUMA SYSTEM ACTIONS"
    }, "Windows automation");
    setWindowsConfirmed(false);
  };

  const loadMemory = async () => {
    if (toolBusy) return;
    setToolBusy(true); setToolStatus("Loading memory"); setToolOutput(""); setError("");
    try {
      const data = await requestJson("/memory");
      setToolOutput(JSON.stringify(data, null, 2));
      setToolStatus("Memory loaded");
    } catch (e) { setError(e.message || "Unable to load memory."); setToolStatus("Memory unavailable"); }
    finally { setToolBusy(false); }
  };

  const clearMemory = async () => {
    if (!window.confirm("Clear LUMA's current conversation memory? This cannot be undone.")) return;
    if (toolBusy) return;
    setToolBusy(true); setToolStatus("Clearing memory"); setToolOutput(""); setError("");
    try {
      const data = await requestJson("/memory/clear", { method: "POST" });
      setToolOutput(data.message || "Conversation memory cleared.");
      setToolStatus("Memory cleared");
    } catch (e) { setError(e.message || "Unable to clear memory."); setToolStatus("Memory operation failed"); }
    finally { setToolBusy(false); }
  };

  const loadStageStatus = async () => {
    if (toolBusy) return;
    setToolBusy(true); setToolStatus("Checking feature status"); setToolOutput(""); setError("");
    try {
      const [stages, windows] = await Promise.all([
        requestJson("/stages/status"), requestJson("/tools/windows-status")
      ]);
      setToolOutput(JSON.stringify({ stages, windows }, null, 2));
      setToolStatus("System status loaded");
    } catch (e) { setError(e.message || "Unable to load stage status."); setToolStatus("Status unavailable"); }
    finally { setToolBusy(false); }
  };

  // =========================================================
  // KEYBOARD
  // =========================================================

  const handleKeyDown = event => {
    if (
      event.key === "Enter" &&
      !event.shiftKey
    ) {
      event.preventDefault();

      if (
        message.trim() &&
        !thinking &&
        !speaking &&
        !visionBusy
      ) {
        sendMessage();
      }
    }
  };

  // =========================================================
  // STATUS
  // =========================================================

  const status = visionBusy
    ? `VISION ${visionMode}`
    : listening
    ? "LISTENING"
    : speaking
    ? "SPEAKING"
    : toolBusy
    ? "RUNNING TOOL"
    : thinking
    ? "THINKING"
    : "READY";

  const busy =
    thinking ||
    speaking ||
    visionBusy ||
    toolBusy;

  // =========================================================
  // UI
  // =========================================================

  if (!showAssistant) {
  return <LumaLogin onLogin={() => setShowAssistant(true)} />;
}

return (
    <main className="luma-app">
      <style>{`
        .luma-quick-actions{display:flex;justify-content:center;align-items:center;gap:10px;flex-wrap:wrap;margin:18px 0 10px}
        .luma-quick-actions button{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-width:94px;padding:10px 17px;border:1px solid rgba(0,155,255,.8);border-radius:999px;background:rgba(0,28,62,.72);color:#eef8ff;font:inherit;cursor:pointer;transition:background .2s ease,box-shadow .2s ease,transform .2s ease}
        .luma-quick-actions button span{font-size:18px;color:#c7f7ff}
        .luma-quick-actions button:hover:not(:disabled){background:rgba(0,111,255,.32);box-shadow:0 0 16px rgba(0,174,255,.38);transform:translateY(-1px)}
        .luma-quick-actions button:disabled{opacity:.45;cursor:not-allowed}
        .luma-audio-wave{height:76px;width:min(100%,680px);margin:12px auto 0;display:flex;align-items:center;justify-content:center;gap:5px;overflow:hidden;position:relative}
        .luma-audio-wave:before{content:"";position:absolute;left:2%;right:2%;top:50%;height:1px;background:linear-gradient(90deg,transparent,rgba(0,211,255,.45),rgba(255,193,70,.7),rgba(0,211,255,.45),transparent)}
        .luma-audio-wave span{display:block;flex:0 0 3px;height:5px;max-height:66px;border-radius:5px;background:linear-gradient(180deg,#14f4ff,#008cff);box-shadow:0 0 8px rgba(0,216,255,.65);transform:scaleY(.35);opacity:.75;transition:height .18s ease}
        .luma-audio-wave.is-speaking span{animation:lumaWaveSpeak .72s ease-in-out infinite alternate;animation-delay:var(--bar-delay);opacity:1}
        .luma-audio-wave.is-thinking span{animation:lumaWaveThink 1.05s ease-in-out infinite alternate;animation-delay:var(--bar-delay);opacity:.9}
        @keyframes lumaWaveSpeak{0%{transform:scaleY(.22)}25%{transform:scaleY(.7)}50%{transform:scaleY(1)}75%{transform:scaleY(.42)}100%{transform:scaleY(.8)}}
        @keyframes lumaWaveThink{0%{transform:scaleY(.18);opacity:.35}100%{transform:scaleY(.7);opacity:1}}
        @media(prefers-reduced-motion:reduce){.luma-audio-wave.is-speaking span,.luma-audio-wave.is-thinking span{animation-duration:2.5s}.luma-quick-actions button{transition:none}}
      `}</style>

      <div className="ambient" />

      <section className="stage">

        {/* =====================================================
            LUMA TOOLS BUTTON
            ===================================================== */}

        <button
          className={`tools-toggle ${
            toolsOpen ? "active" : ""
          }`}
          onClick={() =>
            setToolsOpen(value => !value)
          }
          aria-label="Open LUMA tools"
          title="LUMA Tools"
          disabled={busy || listening}
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
          >
            <line
              x1="4"
              y1="6"
              x2="20"
              y2="6"
            />

            <line
              x1="4"
              y1="12"
              x2="20"
              y2="12"
            />

            <line
              x1="4"
              y1="18"
              x2="20"
              y2="18"
            />
          </svg>
        </button>

        {/* =====================================================
            LUMA TOOLS MENU
            ===================================================== */}

        {toolsOpen && (
          <div className="tools-menu">

            <div className="tools-menu-title">
              LUMA TOOLS
            </div>

            {/* =================================================
                VISION TOOLS
                ================================================= */}

            <div className="vision-controls">

              {/* SCREEN */}
              <button
                className="vision-button"
                onClick={() => {
                  setToolsOpen(false);
                  analyzeScreen();
                }}
                disabled={
                  busy ||
                  listening
                }
                title="Analyze your screen"
              >
                <Icon type="screen" />
                <span>SCREEN</span>
              </button>

              {/* CAMERA */}
              <button
                className="vision-button"
                onClick={() => {
                  setToolsOpen(false);
                  analyzeCamera();
                }}
                disabled={
                  busy ||
                  listening
                }
                title="Analyze camera view"
              >
                <Icon type="camera" />
                <span>CAMERA</span>
              </button>

              {/* IMAGE */}
              <button
                className="vision-button"
                onClick={() => {
                  setToolsOpen(false);
                  chooseImage("analyze");
                }}
                disabled={
                  busy ||
                  listening
                }
                title="Analyze an image"
              >
                <Icon type="image" />
                <span>IMAGE</span>
              </button>

              {/* OCR */}
              <button
                className="vision-button"
                onClick={() => {
                  setToolsOpen(false);
                  chooseImage("ocr");
                }}
                disabled={
                  busy ||
                  listening
                }
                title="Extract text from an image"
              >
                <Icon type="ocr" />
                <span>OCR</span>
              </button>

            </div>

            <div className="tools-menu-section">
              <div className="tools-menu-section-title">AI AGENTS</div>
              <button className="agent-tool-button" onClick={() => showTool("browser")} disabled={busy || listening}><span className="tool-label">BROWSER RESEARCH</span><span className="agent-tool-badge">12</span></button>
              <button className="agent-tool-button" onClick={() => showTool("coding")}><span className="tool-label">CODING ASSISTANT</span><span className="agent-tool-badge">13</span></button>
              <button className="agent-tool-button" onClick={() => showTool("tutor")}><span className="tool-label">AI TUTOR / MATH</span><span className="agent-tool-badge">15</span></button>
              <button className="agent-tool-button" onClick={() => showTool("document")} disabled={busy || listening}><span className="tool-label">DOCUMENT ANALYSIS</span><span className="agent-tool-badge">17</span></button>
              <button className="agent-tool-button" onClick={() => showTool("router")} disabled={busy || listening}><span className="tool-label">MULTI-AGENT ROUTER</span><span className="agent-tool-badge">18</span></button>
            </div>
            <div className="tools-menu-section">
              <div className="tools-menu-section-title">SYSTEM & MEMORY</div>
              <button className="agent-tool-button" onClick={() => showTool("windows")} disabled={busy || listening}><span className="tool-label">WINDOWS AUTOMATION</span><span className="agent-tool-badge">5/16</span></button>
              <button className="agent-tool-button" onClick={() => { setToolsOpen(false); showTool("memory"); loadMemory(); }} disabled={busy || listening}><span className="tool-label">PERSISTENT MEMORY</span><span className="agent-tool-badge">14</span></button>
              <button className="agent-tool-button" onClick={() => { setToolsOpen(false); showTool("status"); loadStageStatus(); }} disabled={busy || listening}><span className="tool-label">SYSTEM / STAGE STATUS</span><span className="agent-tool-badge">STATUS</span></button>
            </div>
          </div>
        )}

        {activeTool && (
          <section className="agent-tool-panel" style={{ position: "absolute", zIndex: 60, top: "90px", right: toolsOpen ? "260px" : "24px" }}>
            <button type="button" className="agent-tool-submit" style={{ float: "right", minHeight: "30px", padding: "5px 10px" }} onClick={() => { setActiveTool(""); setToolOutput(""); setToolStatus(""); }}>CLOSE</button>
            <h2>{({ browser: "BROWSER RESEARCH", coding: "CODING ASSISTANT", tutor: "AI TUTOR & MATH", document: "DOCUMENT ANALYSIS", router: "MULTI-AGENT ROUTER", windows: "WINDOWS AUTOMATION", memory: "PERSISTENT MEMORY", status: "SYSTEM STATUS" })[activeTool]}</h2>
            {activeTool === "browser" && <form className="agent-tool-form" onSubmit={e => { e.preventDefault(); runBrowserAgent(); }}>
              <p>Read-only page research. LUMA will not submit forms or make purchases.</p>
              <input type="url" value={browserUrl} onChange={e => setBrowserUrl(e.target.value)} placeholder="https://example.com" required />
              <textarea value={browserInstruction} onChange={e => setBrowserInstruction(e.target.value)} placeholder="What should LUMA find?" />
              <button className="agent-tool-submit" disabled={toolBusy}>RESEARCH PAGE</button>
            </form>}
            {activeTool === "coding" && <form className="agent-tool-form" onSubmit={e => { e.preventDefault(); runCodingAgent(); }}>
              <p>Generated code is returned as text and is not executed automatically.</p>
              <select value={codingLanguage} onChange={e => setCodingLanguage(e.target.value)}><option value="python">Python</option><option value="javascript">JavaScript</option><option value="typescript">TypeScript</option><option value="java">Java</option><option value="c">C</option><option value="cpp">C++</option><option value="sql">SQL</option><option value="html/css">HTML/CSS</option></select>
              <textarea value={codingRequest} onChange={e => setCodingRequest(e.target.value)} placeholder="Describe the coding task or error..." required />
              <textarea value={codingSource} onChange={e => setCodingSource(e.target.value)} placeholder="Existing code (optional)" />
              <button className="agent-tool-submit" disabled={toolBusy}>GENERATE / DEBUG</button>
            </form>}
            {activeTool === "tutor" && <form className="agent-tool-form" onSubmit={e => { e.preventDefault(); runTutorAgent(); }}>
              <p>Ask a study question or enter a mathematical problem for a step-by-step explanation.</p>
              <textarea value={tutorProblem} onChange={e => setTutorProblem(e.target.value)} placeholder="e.g. Solve 2x + 5 = 17 step by step" required />
              <button className="agent-tool-submit" disabled={toolBusy}>SOLVE / EXPLAIN</button>
            </form>}
            {activeTool === "document" && <form className="agent-tool-form" onSubmit={e => { e.preventDefault(); runDocumentAgent(); }}>
              <p>Use a full file path under Desktop, Documents, Downloads, Pictures, Videos, or Music. PDF/DOCX extractors may require optional packages.</p>
              <input value={documentPath} onChange={e => setDocumentPath(e.target.value)} placeholder="C:\Users\you\Documents\file.pdf" required />
              <textarea value={documentQuestion} onChange={e => setDocumentQuestion(e.target.value)} placeholder="What should LUMA do with this file?" />
              <button className="agent-tool-submit" disabled={toolBusy}>ANALYZE FILE</button>
            </form>}
            {activeTool === "router" && <form className="agent-tool-form" onSubmit={e => { e.preventDefault(); runRouterAgent(); }}>
              <p>LUMA chooses a specialist agent. System actions are not run by the router.</p>
              <textarea value={routeTask} onChange={e => setRouteTask(e.target.value)} placeholder="Describe the task..." required />
              <button className="agent-tool-submit" disabled={toolBusy}>ROUTE TASK</button>
            </form>}
            {activeTool === "windows" && <form className="agent-tool-form" onSubmit={e => { e.preventDefault(); runWindowsAction(); }}>
              <div className="agent-tool-warning">Only allowlisted, non-destructive actions are available here. Shutdown, restart, deletion and arbitrary shell commands are not supported by this panel.</div>
              <select value={windowsAction} onChange={e => setWindowsAction(e.target.value)}><option value="volume_up">Volume up</option><option value="volume_down">Volume down</option><option value="volume_mute">Mute/unmute volume</option><option value="screenshot">Take screenshot</option><option value="open_app">Open application</option><option value="open_folder">Open common folder</option></select>
              {["open_app", "open_folder"].includes(windowsAction) && <input value={windowsTarget} onChange={e => setWindowsTarget(e.target.value)} placeholder={windowsAction === "open_app" ? "Application, e.g. notepad" : "Folder, e.g. documents"} required />}
              <label className="agent-tool-warning"><input type="checkbox" checked={windowsConfirmed} onChange={e => setWindowsConfirmed(e.target.checked)} /> I reviewed and confirm this action.</label>
              <button className="agent-tool-submit agent-tool-confirm" disabled={toolBusy || !windowsConfirmed}>RUN CONFIRMED ACTION</button>
            </form>}
            {activeTool === "memory" && <div className="agent-tool-form"><p>Inspect or clear LUMA's current conversation memory.</p><div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}><button className="agent-tool-submit" type="button" disabled={toolBusy} onClick={loadMemory}>REFRESH MEMORY</button><button className="agent-tool-submit agent-tool-confirm" type="button" disabled={toolBusy} onClick={clearMemory}>CLEAR MEMORY</button></div></div>}
            {activeTool === "status" && <div className="agent-tool-form"><p>Backend feature readiness and Windows resource status.</p><button className="agent-tool-submit" type="button" disabled={toolBusy} onClick={loadStageStatus}>REFRESH STATUS</button></div>}
            {toolStatus && <div className="agent-tool-status" style={{ marginTop: "12px" }}>{toolStatus}</div>}
            {toolOutput && <pre className="agent-tool-output">{toolOutput}</pre>}
          </section>
        )}

        {/* =====================================================
            LUMA FACE
            ===================================================== */}

        <div className={`face-wrap ${speaking ? "is-speaking" : ""} ${listening ? "is-listening" : ""} ${thinking ? "is-thinking" : ""}`}>

          <div className="face-glow" />

          <img
            className="luma-face"
           src={`${import.meta.env.BASE_URL}luma-face.png`}
            alt="LUMA AI"
            draggable="false"
          />

        </div>

        {/* =====================================================
            RESPONSE CARD
            ===================================================== */}

        <section className="response-card">

          <div className="response-title">

            <span className="dot" />

            LUMA

            {visionBusy && (
              <span className="vision-badge">VISION</span>
            )}
            {toolBusy && (
              <span className="vision-badge">AGENT</span>
            )}

          </div>

          <div className="response-text"><ReactMarkdown remarkPlugins={[remarkGfm]}>{response}</ReactMarkdown></div>

          {generatedImage && (
            <div className="luma-generated-image">
              <img
                src={generatedImage}
                alt="Image generated by LUMA"
                style={{ display: "block", width: "100%", maxWidth: "640px", height: "auto", borderRadius: "12px", marginTop: "14px" }}
              />
              <a href={generatedImage} target="_blank" rel="noreferrer" style={{ display: "inline-block", marginTop: "8px" }}>
                Open full image
              </a>
            </div>
          )}

          {/* QUICK ACTIONS: these open the relevant tool or prepare the chat input. */}
          <div className="luma-quick-actions" role="group" aria-label="Quick actions">
            <button type="button" onClick={() => showTool("coding")}>
              <span aria-hidden="true">&lt;/&gt;</span> Code
            </button>
            <button type="button" onClick={() => showTool("tutor")}>
              <span aria-hidden="true">▦</span> Math
            </button>
            <button type="button" onClick={() => { setMessage("Teach me "); setError(""); }}>
              <span aria-hidden="true">◇</span> Learn
            </button>
            <button type="button" onClick={() => { setMessage("Help me plan these tasks: "); setError(""); }}>
              <span aria-hidden="true">☑</span> Tasks
            </button>
            <button type="button" onClick={() => { setToolsOpen(value => !value); setActiveTool(""); }}>
              <span aria-hidden="true">•••</span> More
            </button>
          </div>

          {/* Animated audio bars react to LUMA thinking and speaking state. */}
          <div className={`luma-audio-wave ${speaking ? "is-speaking" : ""} ${thinking ? "is-thinking" : ""}`} role="img" aria-label={speaking ? "LUMA is speaking" : thinking ? "LUMA is preparing a response" : "Audio waveform idle"}>
            {Array.from({ length: 39 }, (_, index) => (
              <span key={index} style={{ "--bar-index": index, "--bar-delay": `${index * 23}ms` }} />
            ))}
          </div>

        </section>

        {/* =====================================================
            STATUS
            ===================================================== */}

        <div
          className={`ready-status ${
            visionBusy
              ? "vision-status"
              : ""
          }`}
        >
          <span />
          {status}
        </div>

        {/* =====================================================
            HIDDEN IMAGE INPUT
            ===================================================== */}

        <input
          ref={imageInputRef}
          type="file"
          accept="image/png,image/jpeg,image/webp,image/bmp"
          hidden
          onChange={
            handleImageSelected
          }
        />

        {/* =====================================================
            TEXT + MICROPHONE COMMAND BAR
            ===================================================== */}

        <section className="command-bar">

          {/* MICROPHONE */}

          <button
            className={`mic-button ${
              listening
                ? "active"
                : ""
            }`}
            onClick={toggleMic}
            disabled={busy}
            title="Talk to LUMA"
          >
            <Icon type="mic" />
          </button>

          {/* TEXT INPUT */}

          <div className="input-shell">

            <input
              value={message}
              onChange={event =>
                setMessage(
                  event.target.value
                )
              }
              onKeyDown={
                handleKeyDown
              }
              disabled={busy}
              placeholder={
                visionBusy
                  ? "LUMA Vision is working..."
                  : "Talk to LUMA..."
              }
            />

            {/* LANGUAGE */}

            <div className="language-picker">

              <Icon type="globe" />

              <span>
                {languageName}
              </span>

              <select
                value={
                  languageCode
                }
                onChange={event =>
                  setDetectedLanguage(
                    event.target.value,
                    LANGUAGES[
                      event.target.value
                    ]
                  )
                }
                disabled={busy}
                aria-label="Language"
              >
                {Object.entries(
                  LANGUAGES
                ).map(
                  ([code, name]) => (
                    <option
                      key={code}
                      value={code}
                    >
                      {name}
                    </option>
                  )
                )}
              </select>

              <b>âŒ„</b>

            </div>

          </div>

          {/* SEND */}

          <button
            className="send-button"
            onClick={() =>
              sendMessage()
            }
            disabled={
              !message.trim() ||
              thinking ||
              speaking ||
              visionBusy
            }
          >
            <Icon type="send" />
            <span>SEND</span>
          </button>

        </section>

        {/* =====================================================
            ERROR
            ===================================================== */}

        {error && (
          <div className="error">
            {error}
          </div>
        )}

      </section>

    </main>
  );
}

export default App;
