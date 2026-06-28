# MJ - Master Implementation Phases

This document outlines the step-by-step master plan for the continuous evolution of MJ.

## [COMPLETED] Phase 1: The Core Foundation
- [x] Basic 3-Layer Architecture (Skills -> Scraper -> LLM)
- [x] Web API (FastAPI) and Static UI setup
- [x] Integration with Ollama for offline LLM support
- [x] System skills (Battery, Ping, Time)

## [COMPLETED] Phase 2: Voice & Extensibility
- [x] Implement offline Speech-to-Text (STT) using `faster-whisper`
- [x] Add Voice Recording to Web UI (`app.js` MediaRecorder)
- [x] Build dynamic Plugin Loader and first Plugin (`weather_plugin.py`)
- [x] Windows Registry App Scanner (auto-generates `app.env`)
- [x] NLP pipeline enhancements for compound contextual commands

---

## [CURRENT] Phase 3: Long-Term Memory & Proactive Intelligence
**Goal:** Give MJ the ability to remember things across sessions and act on its own without being explicitly prompted every time.

- **Step 3.1: SQLite Memory Vault**
  - Implement a vector-based or keyword-based memory system using SQLite (`knowledge.db`).
  - Add a skill for the user to explicitly tell MJ to remember something (e.g., "MJ, remember my favorite color is blue").
  - Update `core/router.py` to fetch relevant personal facts from the database and inject them into the Ollama system prompt.

- **Step 3.2: Scheduled Tasks & Reminders**
  - Implement a scheduling engine.
  - Create a plugin to set alarms, timers, and background reminders.
  - Enable MJ to proactively push notifications to the Web UI or Windows Desktop when a reminder triggers.

- **Step 3.3: Web Search Integration**
  - Integrate a true search API (like DuckDuckGo or Searx) into `scraper.engine` for live web intelligence when the LLM lacks recent information.

---

## Phase 4: Desktop Automation & Vision
**Goal:** Allow MJ to control the PC like a human and see the screen.

- **Step 4.1: OS Automation Macros**
  - Use `pyautogui` and `keyboard` to create skills for OS control (volume control, brightness, locking PC, minimizing windows, typing text).
- **Step 4.2: Multimodal Vision (Optional)**
  - Integrate `llava` or a similar vision model in Ollama.
  - Add a feature to take a screenshot and pass it to MJ so it can read errors or describe the screen.

---

## Phase 5: Voice Output (TTS) & Persona Evolution
**Goal:** Complete the voice loop so MJ can speak back with natural-sounding Hindi/Hinglish.

- **Step 5.1: Text-to-Speech (TTS)**
  - Integrate `edge-tts` (Cloud) or `pyttsx3` (Offline) into the Web UI so the browser speaks the response.
  - Add a toggle in the UI to turn speech output on/off.
- **Step 5.2: Emotional Context**
  - Tune the Ollama prompt to include emotional markers (e.g., `*laughs*`, `*sighs*`).
  - Map emotional markers to UI animations or voice modulations.
