# ============================================================
# NOVA AI BACKEND
# FastAPI + Ollama + Faster-Whisper + Edge-TTS
# RTX 4060 GPU Optimized
# SPEED + TOOL MANAGER VERSION
# ============================================================

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

import asyncio
import ollama
import tempfile
import os
import uuid
import re
import time
import edge_tts
import urllib.parse
import urllib.request
from html import unescape

from faster_whisper import WhisperModel

# NOVA TOOL MANAGER
from .tools.app_control import open_application
from .tools.system_control import get_system_info, system_summary
from .tools.file_control import open_folder, list_folder


# ============================================================
# APP
# ============================================================

app = FastAPI(
    title="NOVA AI Backend",
    version="3.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# CONFIGURATION
# ============================================================

OLLAMA_MODEL = "qwen3:8b"

# Keep Qwen loaded in RAM/VRAM
OLLAMA_KEEP_ALIVE = -1

# Smaller context improves response speed
OLLAMA_CONTEXT = 2048

# Maximum generated tokens
OLLAMA_MAX_TOKENS = 256

# Conversation history
MAX_HISTORY = 4

# Audio directory
AUDIO_DIR = os.path.join(
    tempfile.gettempdir(),
    "nova_audio"
)

os.makedirs(
    AUDIO_DIR,
    exist_ok=True
)


# ============================================================
# LANGUAGE NAMES
# ============================================================

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "kn": "Kannada",
    "ml": "Malayalam",
    "bn": "Bengali",
    "gu": "Gujarati",
    "mr": "Marathi",
    "pa": "Punjabi",
    "or": "Odia",
    "ur": "Urdu",
    "ja": "Japanese",
    "ko": "Korean",
    "zh": "Chinese",
    "de": "German",
    "fr": "French",
    "es": "Spanish",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian"
}


# ============================================================
# EDGE TTS VOICES
# ============================================================

VOICE_MAP = {
    "en": "en-US-AriaNeural",
    "hi": "hi-IN-SwaraNeural",
    "te": "te-IN-ShrutiNeural",
    "ta": "ta-IN-PallaviNeural",
    "kn": "kn-IN-SapnaNeural",
    "ml": "ml-IN-SobhanaNeural",
    "bn": "bn-IN-TanishaaNeural",
    "gu": "gu-IN-DhwaniNeural",
    "mr": "mr-IN-AarohiNeural",
    "pa": "pa-IN-VaaniNeural",
    "or": "or-IN-SubhasiniNeural",
    "ur": "ur-IN-GulNeural",
    "ja": "ja-JP-NanamiNeural",
    "ko": "ko-KR-SunHiNeural",
    "zh": "zh-CN-XiaoxiaoNeural",
    "de": "de-DE-KatjaNeural",
    "fr": "fr-FR-DeniseNeural",
    "es": "es-ES-ElviraNeural",
    "it": "it-IT-ElsaNeural",
    "pt": "pt-BR-FranciscaNeural",
    "ru": "ru-RU-SvetlanaNeural"
}


# ============================================================
# LANGUAGE ALIASES
# ============================================================

LANGUAGE_ALIASES = {
    "english": "en",
    "eng": "en",

    "hindi": "hi",
    "hindhi": "hi",

    "telugu": "te",

    "tamil": "ta",

    "kannada": "kn",

    "malayalam": "ml",

    "bengali": "bn",
    "bangla": "bn",

    "gujarati": "gu",

    "marathi": "mr",

    "punjabi": "pa",

    "odia": "or",
    "oriya": "or",

    "urdu": "ur",

    "japanese": "ja",

    "korean": "ko",

    "chinese": "zh",
    "mandarin": "zh",

    "german": "de",

    "french": "fr",

    "spanish": "es",

    "italian": "it",

    "portuguese": "pt",

    "russian": "ru"
}


# ============================================================
# LANGUAGE NORMALIZER
# ============================================================

def normalize_language(language):

    if not language:
        return None

    language = str(language).strip().lower()

    if language in VOICE_MAP:
        return language

    if language in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[language]

    return None


# ============================================================
# TEXT LANGUAGE DETECTION
# ============================================================

def detect_text_language(text):

    if not text:
        return "en"

    # Telugu
    if re.search(r"[\u0C00-\u0C7F]", text):
        return "te"

    # Hindi / Devanagari
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"

    # Tamil
    if re.search(r"[\u0B80-\u0BFF]", text):
        return "ta"

    # Kannada
    if re.search(r"[\u0C80-\u0CFF]", text):
        return "kn"

    # Malayalam
    if re.search(r"[\u0D00-\u0D7F]", text):
        return "ml"

    # Bengali
    if re.search(r"[\u0980-\u09FF]", text):
        return "bn"

    # Gujarati
    if re.search(r"[\u0A80-\u0AFF]", text):
        return "gu"

    # Punjabi
    if re.search(r"[\u0A00-\u0A7F]", text):
        return "pa"

    # Odia
    if re.search(r"[\u0B00-\u0B7F]", text):
        return "or"

    # Urdu / Arabic
    if re.search(r"[\u0600-\u06FF]", text):
        return "ur"

    # Korean
    if re.search(r"[\uAC00-\uD7AF]", text):
        return "ko"

    # Japanese
    if re.search(r"[\u3040-\u30FF]", text):
        return "ja"

    # Chinese
    if re.search(r"[\u4E00-\u9FFF]", text):
        return "zh"

    # Russian / Cyrillic
    if re.search(r"[\u0400-\u04FF]", text):
        return "ru"

    return "en"


# ============================================================
# DETECT LANGUAGE COMMAND
# ============================================================

def detect_language_command(text):

    if not text:
        return None

    text_lower = text.lower().strip()

    patterns = [

        r"\bspeak\s+in\s+([a-z]+)",

        r"\bspeak\s+([a-z]+)",

        r"\btalk\s+in\s+([a-z]+)",

        r"\btalk\s+([a-z]+)",

        r"\brespond\s+in\s+([a-z]+)",

        r"\banswer\s+in\s+([a-z]+)",

        r"\breply\s+in\s+([a-z]+)",

        r"\bsay\s+it\s+in\s+([a-z]+)",

        r"\bsay\s+that\s+in\s+([a-z]+)",

        r"\buse\s+([a-z]+)",

        r"\bcontinue\s+in\s+([a-z]+)",

        r"\bfrom\s+now\s+on\s+speak\s+in\s+([a-z]+)",

        r"\bfrom\s+now\s+on\s+speak\s+([a-z]+)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text_lower
        )

        if match:

            language_word = match.group(1)

            language = normalize_language(
                language_word
            )

            if language:
                return language

    # Example:
    # "Tell me about AI in Telugu"

    match = re.search(
        r"\bin\s+([a-z]+)\s*$",
        text_lower
    )

    if match:

        language_word = match.group(1)

        language = normalize_language(
            language_word
        )

        if language:
            return language

    return None


# ============================================================
# VOICE SELECTOR
# ============================================================

def get_voice(language):

    language = normalize_language(language)

    if not language:
        raise ValueError(
            "Unsupported TTS language."
        )

    voice = VOICE_MAP.get(language)

    if not voice:
        raise ValueError(
            f"No TTS voice configured for {language}."
        )

    return voice


# ============================================================
# RTX 4060 FASTER WHISPER
# ============================================================

print()
print("=" * 60)
print("NOVA AI BACKEND")
print("=" * 60)
print()
print(
    "Loading NOVA voice model on RTX 4060..."
)

WHISPER_DEVICE = "cuda"
WHISPER_COMPUTE = "float16"

try:

    whisper_model = WhisperModel(
        "base",
        device=WHISPER_DEVICE,
        compute_type=WHISPER_COMPUTE,
        cpu_threads=4,
        num_workers=1
    )

    print(
        "NOVA voice model ready."
    )

    print(
        "Whisper device: CUDA"
    )

    print(
        "Whisper compute type: float16"
    )

except Exception as e:

    print()
    print(
        "WARNING: RTX 4060 Whisper initialization failed."
    )

    print(
        "ERROR:",
        e
    )

    print(
        "Falling back to CPU..."
    )

    WHISPER_DEVICE = "cpu"
    WHISPER_COMPUTE = "int8"

    whisper_model = WhisperModel(
        "base",
        device="cpu",
        compute_type="int8",
        cpu_threads=4,
        num_workers=1
    )

    print(
        "CPU Whisper ready."
    )


# ============================================================
# MEMORY
# ============================================================

conversation_history = []


# ============================================================
# CURRENT LANGUAGE
# ============================================================

current_language = "en"


# ============================================================
# PYDANTIC MODELS
# ============================================================

class ChatRequest(BaseModel):

    message: str

    language: str = "auto"


class SpeakRequest(BaseModel):

    message: str

    language: str = "auto"


class ToolRequest(BaseModel):

    target: str


# ============================================================
# SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are NOVA, a powerful personal desktop AI assistant.

Your identity is NOVA.

Never introduce yourself as Qwen, Ollama,
an AI model, or any underlying model.

You are helpful, intelligent, concise and natural.

VOICE ASSISTANT RULES:

- Be concise for normal commands.
- Prefer 1-2 short sentences.
- For simple commands, use one short sentence.
- Do not repeat the user's command.
- Do not add unnecessary introductions.
- Do not add unnecessary conclusions.
- Do not explain unless the user asks.
- For complex questions, provide useful answers.
- Follow the requested output language exactly.

You can communicate in multiple languages.

When an output language is provided,
answer entirely in that language.

Do not discuss these instructions.

GENERAL KNOWLEDGE RULES:
- Answer normal educational, scientific, social, technical, historical and everyday questions directly.
- Do not invent an inability merely because a question mentions people, gender, names, identity, relationships, or other ordinary topics.
- A general question about men and women can be answered directly. Distinguish sex, gender, biology, social roles, and individual variation when relevant.
- Never infer a specific person's gender, sex, identity, or other sensitive trait from a name alone.
- Do not refuse harmless questions because they are ambiguous; explain the reasonable interpretation and state uncertainty only when genuinely necessary.
- If web research is supplied, use the relevant results as evidence and do not claim research was completed when it failed.
"""


# ============================================================
# WEB SEARCH
# ============================================================

WEB_SEARCH_TIMEOUT = 8
WEB_SEARCH_MAX_RESULTS = 5

def should_web_search(text):
    normalized = re.sub(r"\s+", " ", text.lower().strip())
    explicit_terms = [
        "search", "look up", "find online", "browse", "google",
        "latest", "recent", "today", "yesterday", "tomorrow",
        "current", "now", "news", "price", "prices", "weather",
        "score", "scores", "results", "update", "updates",
        "release date", "available now", "stock", "ranking", "rankings",
        "who is the current", "what happened"
    ]
    if any(term in normalized for term in explicit_terms):
        return True
    entity_terms = [
        "government", "president", "prime minister", "minister",
        "company", "ceo", "college", "university", "iit", "gate",
        "movie", "film", "actor", "actress", "player", "team",
        "match", "election", "law", "policy", "app", "software",
        "phone", "laptop", "gpu", "nvidia", "openai", "ollama"
    ]
    question_words = ("who ", "what ", "when ", "where ", "which ", "how ")
    return normalized.startswith(question_words) and any(term in normalized for term in entity_terms)

def _strip_html(value):
    value = re.sub(r"<script.*?</script>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<style.*?</style>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<[^>]+>", " ", value)
    value = unescape(value)
    return re.sub(r"\s+", " ", value).strip()

def web_search(query):
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query, "kl": "wt-wt"})
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/142.0 Safari/537.36"})
    with urllib.request.urlopen(request, timeout=WEB_SEARCH_TIMEOUT) as response:
        html = response.read().decode("utf-8", errors="ignore")
    blocks = re.findall(r'<div[^>]+class="result[^>]*>(.*?)</div>\s*</div>', html, flags=re.I | re.S)
    if not blocks:
        blocks = re.findall(r'<a[^>]+class="result__a"[^>]*>.*?</a>.*?(?=<a[^>]+class="result__a"|$)', html, flags=re.I | re.S)
    results=[]
    for block in blocks:
        tm=re.search(r'class="result__a"[^>]*>(.*?)</a>', block, flags=re.I|re.S)
        hm=re.search(r'class="result__a"[^>]+href="([^"]+)"', block, flags=re.I|re.S)
        sm=re.search(r'class="result__snippet"[^>]*>(.*?)</(?:a|div)>', block, flags=re.I|re.S)
        title=_strip_html(tm.group(1)) if tm else ""
        href=unescape(hm.group(1)) if hm else ""
        snippet=_strip_html(sm.group(1)) if sm else ""
        if title and href:
            results.append({"title":title,"url":href,"snippet":snippet})
        if len(results)>=WEB_SEARCH_MAX_RESULTS:
            break
    return results

def format_web_context(results):
    if not results:
        return "No web results were found. Answer from model knowledge and state uncertainty if needed."
    return "WEB RESEARCH RESULTS:\n\n" + "\n\n".join(f"[{i}] {x['title']}\nURL: {x['url']}\nSnippet: {x['snippet']}" for i,x in enumerate(results,1))


# ============================================================
# FAST LOCAL COMMAND ROUTER
# ============================================================

def fast_command(text, language):

    normalized = (
        text.lower()
        .strip()
        .rstrip("?!.")
    )

    # --------------------------------------------------------
    # ENGLISH
    # --------------------------------------------------------

    if language == "en":

        if normalized in [
            "hello",
            "hi",
            "hey",
            "hey nova",
            "hello nova",
            "hi nova"
        ]:

            return "Hello. I'm NOVA."

        if normalized == "good morning":

            return "Good morning. NOVA is ready."

        if normalized == "good afternoon":

            return "Good afternoon. NOVA is ready."

        if normalized == "good evening":

            return "Good evening. NOVA is ready."

        if normalized == "good night":

            return "Good night."

        if normalized in [
            "who are you",
            "what is your name",
            "what are you"
        ]:

            return "I'm NOVA, your personal AI assistant."

        if normalized in [
            "are you there",
            "are you online",
            "nova are you there"
        ]:

            return "I'm online and ready."

        if normalized in [
            "thank you",
            "thanks",
            "thanks nova"
        ]:

            return "You're welcome."

        if normalized in [
            "bye",
            "goodbye"
        ]:

            return "Goodbye."

    # --------------------------------------------------------
    # TELUGU
    # --------------------------------------------------------

    if language == "te":

        if normalized in [
            "నమస్కారం",
            "హాయ్"
        ]:

            return "నమస్కారం. నేను నోవా."

    # --------------------------------------------------------
    # HINDI
    # --------------------------------------------------------

    if language == "hi":

        if normalized in [
            "नमस्ते",
            "हाय"
        ]:

            return "नमस्ते। मैं नोवा हूँ।"

    # --------------------------------------------------------
    # TAMIL
    # --------------------------------------------------------

    if language == "ta":

        if normalized in [
            "வணக்கம்"
        ]:

            return "வணக்கம். நான் நோவா."

    return None


# ============================================================
# TOOL MANAGER
# ============================================================

def handle_tool_command(text):

    normalized = (
        text.lower()
        .strip()
        .rstrip("?!.")
    )

    # ========================================================
    # APPLICATION CONTROL
    # ========================================================

    application_commands = {

        "open chrome": "chrome",
        "open google chrome": "chrome",
        "launch chrome": "chrome",
        "start chrome": "chrome",

        "open edge": "edge",
        "open microsoft edge": "edge",
        "launch edge": "edge",
        "start edge": "edge",

        "open notepad": "notepad",
        "launch notepad": "notepad",
        "start notepad": "notepad",

        "open calculator": "calculator",
        "open calc": "calculator",
        "launch calculator": "calculator",
        "start calculator": "calculator",

        "open paint": "paint",
        "launch paint": "paint",
        "start paint": "paint",

        "open file explorer": "file explorer",
        "open explorer": "explorer",
        "launch file explorer": "file explorer",

        "open settings": "settings",
        "launch settings": "settings",
        "open windows settings": "settings",
    }

    if normalized in application_commands:

        app_name = application_commands[
            normalized
        ]

        result = open_application(
            app_name
        )

        return {
            "handled": True,
            "tool": "open_application",
            "response": result.get(
                "message",
                "Done."
            )
        }

    # ========================================================
    # FOLDER CONTROL
    # ========================================================

    folder_commands = {

        "open downloads": "downloads",
        "open my downloads": "downloads",

        "open documents": "documents",
        "open my documents": "documents",

        "open desktop": "desktop",
        "open my desktop": "desktop",

        "open pictures": "pictures",
        "open my pictures": "pictures",

        "open videos": "videos",
        "open my videos": "videos",

        "open music": "music",
        "open my music": "music",
    }

    if normalized in folder_commands:

        folder_name = folder_commands[
            normalized
        ]

        result = open_folder(
            folder_name
        )

        return {
            "handled": True,
            "tool": "open_folder",
            "response": result.get(
                "message",
                "Done."
            )
        }

    # ========================================================
    # CPU
    # ========================================================

    if normalized in [
        "cpu usage",
        "check cpu",
        "check cpu usage",
        "what is my cpu usage",
        "show cpu usage",
        "tell me my cpu usage"
    ]:

        info = get_system_info()

        return {
            "handled": True,
            "tool": "system_info",
            "response": (
                f"CPU usage is "
                f"{info['cpu_percent']} percent."
            )
        }

    # ========================================================
    # RAM
    # ========================================================

    if normalized in [
        "ram usage",
        "check ram",
        "check memory",
        "memory usage",
        "what is my ram usage",
        "show ram usage",
        "tell me my ram usage"
    ]:

        info = get_system_info()

        return {
            "handled": True,
            "tool": "system_info",
            "response": (
                f"RAM usage is "
                f"{info['ram_percent']} percent. "
                f"{info['ram_used_gb']} GB of "
                f"{info['ram_total_gb']} GB "
                f"is currently used."
            )
        }

    # ========================================================
    # COMPLETE SYSTEM INFORMATION
    # ========================================================

    if normalized in [
        "system information",
        "system info",
        "show system information",
        "show system info",
        "computer information",
        "computer info",
        "show computer information"
    ]:

        return {
            "handled": True,
            "tool": "system_info",
            "response": system_summary()
        }

    return {
        "handled": False
    }


# ============================================================
# OLLAMA WARMUP
# ============================================================

def warmup_ollama():

    print()
    print(
        "Warming up NOVA AI model..."
    )

    start = time.perf_counter()

    try:

        ollama.chat(

            model=OLLAMA_MODEL,

            messages=[
                {
                    "role": "system",
                    "content": "You are NOVA."
                },
                {
                    "role": "user",
                    "content": "Ready?"
                }
            ],

            options={
                "num_predict": 4,
                "num_ctx": 1024,
                "temperature": 0
            },

            keep_alive=OLLAMA_KEEP_ALIVE
        )

        elapsed = (
            time.perf_counter()
            - start
        )

        print(
            f"NOVA model ready in {elapsed:.2f}s"
        )

    except Exception as e:

        print(
            "Ollama warmup skipped:",
            e
        )


# ============================================================
# ROOT / HEALTH CHECK
# ============================================================

@app.get("/")
async def root():

    return {

        "status": "online",

        "assistant": "NOVA",

        "model": OLLAMA_MODEL,

        "whisper": WHISPER_DEVICE,

        "whisper_compute":
            WHISPER_COMPUTE,

        "tts": "Edge TTS",

        "tool_manager": True,

        "speed_mode": True
    }


# ============================================================
# CHAT
# ============================================================

@app.post("/chat")
async def chat(request: ChatRequest):

    global current_language

    total_start = time.perf_counter()

    user_message = (
        request.message
        .strip()
    )

    if not user_message:

        return {

            "response":
                "Please give me a command.",

            "language": "en",

            "language_name":
                "English",

            "voice":
                VOICE_MAP["en"]
        }

    # ========================================================
    # LANGUAGE
    # ========================================================

    command_language = (
        detect_language_command(
            user_message
        )
    )

    requested_language = (
        normalize_language(
            request.language
        )
    )

    if command_language:

        selected_language = (
            command_language
        )

    elif requested_language:

        selected_language = (
            requested_language
        )

    else:

        detected_language = (
            detect_text_language(
                user_message
            )
        )

        if detected_language != "en":

            selected_language = (
                detected_language
            )

        else:

            selected_language = (
                current_language
            )

    current_language = (
        selected_language
    )

    language_name = (
        LANGUAGE_NAMES.get(
            selected_language,
            "English"
        )
    )

    voice = get_voice(
        selected_language
    )

    # ========================================================
    # LOG
    # ========================================================

    print()
    print("=" * 60)
    print("NOVA REQUEST")
    print("=" * 60)

    print(
        "USER:",
        user_message
    )

    print(
        "LANGUAGE:",
        selected_language
    )

    print(
        "VOICE:",
        voice
    )

    # ========================================================
    # TOOL MANAGER
    #
    # IMPORTANT:
    # Tool commands are checked BEFORE Qwen.
    # This gives much faster execution.
    # ========================================================

    tool_result = await asyncio.to_thread(
        handle_tool_command,
        user_message
    )

    if tool_result.get("handled"):

        tool_response = tool_result[
            "response"
        ]

        conversation_history.append(
            {
                "role": "user",
                "content": user_message
            }
        )

        conversation_history.append(
            {
                "role": "assistant",
                "content": tool_response
            }
        )

        if len(
            conversation_history
        ) > MAX_HISTORY:

            del conversation_history[
                :-MAX_HISTORY
            ]

        total_time = (
            time.perf_counter()
            - total_start
        )

        print(
            "TOOL:",
            tool_result.get("tool")
        )

        print(
            "NOVA:",
            tool_response
        )

        print(
            f"TOOL TIME: {total_time:.3f}s"
        )

        print("=" * 60)

        return {

            "response":
                tool_response,

            "language":
                selected_language,

            "language_name":
                language_name,

            "voice":
                voice,

            "fast":
                True,

            "tool_used":
                True,

            "tool":
                tool_result.get(
                    "tool"
                ),

            "timing": {

                "total":
                    round(
                        total_time,
                        3
                    )
            }
        }

    # ========================================================
    # FAST COMMAND
    # ========================================================

    fast_response = fast_command(
        user_message,
        selected_language
    )

    if fast_response:

        total_time = (
            time.perf_counter()
            - total_start
        )

        print(
            "FAST ROUTER USED"
        )

        print(
            "NOVA:",
            fast_response
        )

        print(
            f"TOTAL TIME: {total_time:.3f}s"
        )

        print("=" * 60)

        conversation_history.append(
            {
                "role": "user",
                "content": user_message
            }
        )

        conversation_history.append(
            {
                "role": "assistant",
                "content": fast_response
            }
        )

        if len(
            conversation_history
        ) > MAX_HISTORY:

            del conversation_history[
                :-MAX_HISTORY
            ]

        return {

            "response":
                fast_response,

            "language":
                selected_language,

            "language_name":
                language_name,

            "voice":
                voice,

            "fast":
                True,

            "tool_used":
                False,

            "web_used":
                web_used,

            "timing": {

                "total":
                    round(
                        total_time,
                        3
                    )
            }
        }

    # ========================================================
    # WEB RESEARCH
    # ========================================================

    web_context = ""
    web_used = False

    if should_web_search(user_message):
        print("WEB SEARCH: ENABLED")
        try:
            search_results = await asyncio.to_thread(web_search, user_message)
            if search_results:
                web_context = format_web_context(search_results)
                web_used = True
                print("WEB RESULTS:", len(search_results))
            else:
                print("WEB RESULTS: 0")
        except Exception as search_error:
            print("WEB SEARCH ERROR:", search_error)
            web_context = "WEB SEARCH FAILED. Answer from model knowledge. Do not pretend web research was completed."

    # ========================================================
    # MEMORY
    # ========================================================

    conversation_history.append(
        {
            "role": "user",
            "content": user_message
        }
    )

    if len(
        conversation_history
    ) > MAX_HISTORY:

        del conversation_history[
            :-MAX_HISTORY
        ]

    # ========================================================
    # LANGUAGE INSTRUCTION
    # ========================================================

    language_instruction = f"""
OUTPUT LANGUAGE:
{language_name}

Language code:
{selected_language}

Answer entirely in {language_name}.

Do not answer in English unless English
is the selected output language.

Keep the response concise unless
the user explicitly asks for detail.
"""

    # ========================================================
    # OLLAMA MESSAGES
    # ========================================================

    messages = [

        {
            "role": "system",

            "content":
                SYSTEM_PROMPT
                + "\n"
                + language_instruction
                + "\n\n"
                + web_context
                + "\n\nAnswer normal knowledge questions directly. If web research is present, use it for current or entity-specific facts."
        }

    ]

    messages.extend(
        conversation_history
    )

    # ========================================================
    # OLLAMA
    # ========================================================

    llm_start = time.perf_counter()

    try:

        # Ollama's Python call is synchronous.
        # Run it in a worker thread so FastAPI
        # remains responsive.

        response = await asyncio.to_thread(

            ollama.chat,

            model=OLLAMA_MODEL,

            messages=messages,

            think=False,

            options={

                "temperature": 0.2,

                "num_predict":
                    OLLAMA_MAX_TOKENS,

                "num_ctx":
                    OLLAMA_CONTEXT
            },

            keep_alive=
                OLLAMA_KEEP_ALIVE
        )

        nova_response = (
            response
            .get("message", {})
            .get("content", "")
            .strip()
        )

    except Exception as e:

        print(
            "OLLAMA ERROR:",
            e
        )

        return {

            "response":
                "I could not connect to my local AI model.",

            "language":
                selected_language,

            "language_name":
                language_name,

            "voice":
                voice,

            "error":
                str(e)
        }

    llm_time = (
        time.perf_counter()
        - llm_start
    )

    # ========================================================
    # RESPONSE MEMORY
    # ========================================================

    conversation_history.append(
        {
            "role": "assistant",
            "content":
                nova_response
        }
    )

    if len(
        conversation_history
    ) > MAX_HISTORY:

        del conversation_history[
            :-MAX_HISTORY
        ]

    # ========================================================
    # RESPONSE LANGUAGE SAFETY
    # ========================================================

    actual_response_language = (
        detect_text_language(
            nova_response
        )
    )

    if actual_response_language != "en":

        selected_language = (
            actual_response_language
        )

        current_language = (
            selected_language
        )

        language_name = (
            LANGUAGE_NAMES.get(
                selected_language,
                language_name
            )
        )

        voice = get_voice(
            selected_language
        )

    # ========================================================
    # TIMING
    # ========================================================

    total_time = (
        time.perf_counter()
        - total_start
    )

    print()
    print(
        "NOVA:",
        nova_response
    )

    print(
        "FINAL LANGUAGE:",
        selected_language
    )

    print(
        "FINAL VOICE:",
        voice
    )

    print(
        f"LLM TIME: {llm_time:.2f}s"
    )

    print(
        f"TOTAL CHAT TIME: {total_time:.2f}s"
    )

    print("=" * 60)

    return {

        "response":
            nova_response,

        "language":
            selected_language,

        "language_name":
            language_name,

        "voice":
            voice,

        "fast":
            False,

        "tool_used":
            False,

        "timing": {

            "llm":
                round(
                    llm_time,
                    3
                ),

            "total":
                round(
                    total_time,
                    3
                )
        }
    }


# ============================================================
# TOOL API
# ============================================================

@app.post("/tools/open-app")
async def tool_open_app(
    request: ToolRequest
):

    result = await asyncio.to_thread(
        open_application,
        request.target
    )

    return result


@app.post("/tools/open-folder")
async def tool_open_folder(
    request: ToolRequest
):

    result = await asyncio.to_thread(
        open_folder,
        request.target
    )

    return result


@app.get("/tools/system-info")
async def tool_system_info():

    result = await asyncio.to_thread(
        get_system_info
    )

    return result


@app.post("/tools/list-folder")
async def tool_list_folder(
    request: ToolRequest
):

    result = await asyncio.to_thread(
        list_folder,
        request.target
    )

    return result


# ============================================================
# TRANSCRIBE
# ============================================================

@app.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...)
):

    start_time = time.perf_counter()

    suffix = os.path.splitext(
        file.filename or ".webm"
    )[1]

    temp_path = os.path.join(

        tempfile.gettempdir(),

        f"nova_input_"
        f"{uuid.uuid4()}"
        f"{suffix}"
    )

    try:

        # ====================================================
        # READ AUDIO
        # ====================================================

        contents = (
            await file.read()
        )

        with open(
            temp_path,
            "wb"
        ) as f:

            f.write(contents)

        # ====================================================
        # WHISPER
        # ====================================================

        segments, info = (
            whisper_model.transcribe(

                temp_path,

                beam_size=1,

                best_of=1,

                temperature=0,

                vad_filter=True,

                vad_parameters={

                    "min_silence_duration_ms":
                        300
                },

                condition_on_previous_text=False,

                without_timestamps=True
            )
        )

        # ====================================================
        # BUILD TEXT
        # ====================================================

        text_parts = []

        for segment in segments:

            segment_text = (
                segment.text.strip()
            )

            if segment_text:

                text_parts.append(
                    segment_text
                )

        text = " ".join(
            text_parts
        ).strip()

        # ====================================================
        # LANGUAGE
        # ====================================================

        detected_language = (
            info.language
            if info.language
            else "en"
        )

        detected_language = (
            normalize_language(
                detected_language
            )
            or "en"
        )

        language_name = (
            LANGUAGE_NAMES.get(
                detected_language,
                "English"
            )
        )

        # ====================================================
        # TIMING
        # ====================================================

        processing_time = (
            time.perf_counter()
            - start_time
        )

        print()
        print("-" * 60)

        print(
            "VOICE TRANSCRIPTION"
        )

        print(
            "TEXT:",
            text
        )

        print(
            "LANGUAGE:",
            detected_language
        )

        print(
            f"WHISPER TIME: "
            f"{processing_time:.2f}s"
        )

        print("-" * 60)

        return {

            "text":
                text,

            "language":
                detected_language,

            "language_name":
                language_name,

            "timing":
                round(
                    processing_time,
                    3
                )
        }

    except Exception as e:

        print(
            "TRANSCRIPTION ERROR:",
            e
        )

        return {

            "text":
                "",

            "language":
                "en",

            "language_name":
                "English",

            "error":
                str(e)
        }

    finally:

        if os.path.exists(
            temp_path
        ):

            try:

                os.remove(
                    temp_path
                )

            except Exception:

                pass


# ============================================================
# TEXT TO SPEECH
# ============================================================

@app.post("/speak")
async def speak(
    request: SpeakRequest
):

    start_time = time.perf_counter()

    text = (
        request.message
        .strip()
    )

    if not text:

        return {

            "success":
                False,

            "error":
                "No text provided."
        }

    # ========================================================
    # LANGUAGE
    # ========================================================

    requested_language = (
        normalize_language(
            request.language
        )
    )

    actual_text_language = (
        detect_text_language(
            text
        )
    )

    if actual_text_language != "en":

        selected_language = (
            actual_text_language
        )

    elif requested_language:

        selected_language = (
            requested_language
        )

    else:

        selected_language = (
            current_language
        )

    language_name = (
        LANGUAGE_NAMES.get(
            selected_language,
            "English"
        )
    )

    # ========================================================
    # VOICE
    # ========================================================

    try:

        voice = get_voice(
            selected_language
        )

    except Exception as e:

        print(
            "TTS LANGUAGE ERROR:",
            e
        )

        return {

            "success":
                False,

            "error":
                str(e)
        }

    print()
    print("-" * 60)

    print(
        "NOVA TTS"
    )

    print(
        "TEXT:",
        text
    )

    print(
        "LANGUAGE:",
        selected_language
    )

    print(
        "VOICE:",
        voice
    )

    # ========================================================
    # OUTPUT
    # ========================================================

    filename = (
        f"nova_"
        f"{uuid.uuid4().hex}"
        f".mp3"
    )

    output_file = os.path.join(
        AUDIO_DIR,
        filename
    )

    try:

        # ====================================================
        # EDGE TTS
        # ====================================================

        communicate = (
            edge_tts.Communicate(

                text=text,

                voice=voice,

                rate="+0%",

                volume="+0%",

                pitch="+0Hz"
            )
        )

        await communicate.save(
            output_file
        )

        # ====================================================
        # VERIFY
        # ====================================================

        if not os.path.exists(
            output_file
        ):

            raise RuntimeError(
                "TTS audio file was not created."
            )

        file_size = os.path.getsize(
            output_file
        )

        if file_size <= 0:

            raise RuntimeError(
                "TTS audio file is empty."
            )

        processing_time = (
            time.perf_counter()
            - start_time
        )

        print(
            f"TTS TIME: "
            f"{processing_time:.2f}s"
        )

        print(
            "AUDIO:",
            filename
        )

        print("-" * 60)

        return {

            "success":
                True,

            "audio":
                filename,

            "language":
                selected_language,

            "language_name":
                language_name,

            "voice":
                voice,

            "timing":
                round(
                    processing_time,
                    3
                )
        }

    except Exception as e:

        print(
            "TTS ERROR:",
            e
        )

        if os.path.exists(
            output_file
        ):

            try:

                os.remove(
                    output_file
                )

            except Exception:

                pass

        return {

            "success":
                False,

            "error":
                str(e)
        }


# ============================================================
# AUDIO FILE
# ============================================================

@app.get(
    "/audio/{filename}"
)
async def get_audio(
    filename: str
):

    safe_filename = (
        os.path.basename(
            filename
        )
    )

    file_path = os.path.join(
        AUDIO_DIR,
        safe_filename
    )

    if not os.path.exists(
        file_path
    ):

        return {

            "error":
                "Audio file not found."
        }

    return FileResponse(

        file_path,

        media_type="audio/mpeg"
    )


# ============================================================
# MEMORY
# ============================================================

@app.get("/memory")
async def get_memory():

    return {

        "memory":
            conversation_history,

        "count":
            len(
                conversation_history
            )
    }


# ============================================================
# CLEAR MEMORY
# ============================================================

@app.post(
    "/memory/clear"
)
async def clear_memory():

    global conversation_history

    conversation_history = []

    return {

        "success":
            True,

        "message":
            "NOVA conversation memory cleared."
    }


# ============================================================
# SERVER START
# ============================================================

if __name__ == "__main__":

    import uvicorn

    print()
    print("=" * 60)

    print(
        "NOVA BACKEND STARTING"
    )

    print("=" * 60)

    print()

    print(
        "AI MODEL:",
        OLLAMA_MODEL
    )

    print(
        "WHISPER:",
        WHISPER_DEVICE
    )

    print(
        "WHISPER COMPUTE:",
        WHISPER_COMPUTE
    )

    print(
        "TTS: Edge TTS"
    )

    print(
        "TOOL MANAGER: ENABLED"
    )

    print(
        "FAST MODE: ENABLED"
    )

    print(
        "WEB SEARCH: ENABLED"
    )

    print(
        "OLLAMA THINKING: DISABLED"
    )

    print(
        "API: http://127.0.0.1:8000"
    )

    print()

    # ========================================================
    # MODEL WARMUP
    # ========================================================

    warmup_ollama()

    print()

    print(
        "NOVA is ready."
    )

    print("=" * 60)

    # ========================================================
    # START FASTAPI
    # ========================================================

    uvicorn.run(

        app,

        host="127.0.0.1",

        port=8000,

        reload=False,

        log_level="warning"
    )