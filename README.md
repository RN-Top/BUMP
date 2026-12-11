# # AI Beat Studio

A hybrid AI music production studio built for granular control over beats, layered textures, and realistic custom vocals. Unlike one-click generators, **AI Beat Studio** pairs a deterministic beat sequencer with generative AI prompts and real-time voice monitoring/conversion.

---

## Features

- **Interactive Beat Sequencer:** Multi-track step sequencer grid for programming intricate, percussive drum patterns and selecting individual instrument panels.
- **Hybrid AI Generation:** Combines structured text prompts (powered by an LLM like Claude) with open-source audio models (such as Meta's AudioCraft or Stable Audio Open) for rich instrumentation and layered textures.
- **Synchronized Vocal Monitoring:** Low-latency Web Audio API routing lets you hear the backing track in real time while recording your vocals—solving the isolated recording issue found in standard AI music tools.
- **Custom Voice Training & Conversion:** Capture clean vocal takes to train a custom voice model or apply real-time voice conversion onto generated tracks so the vocals sound human and match your exact style.

---

## Tech Stack

- **Frontend:** HTML5, Tailwind CSS, React (UMD / single-file prototype ready for Claude Artifacts or local browser testing)
- **Audio Engine:** Web Audio API (`AudioContext`, real-time mic input monitoring, step-sequencer timing)
- **AI & Backend (Planned Architecture):**
  - **Prompt & Control Logic:** Anthropic Claude API (translates UI parameters and lyric ideas into structured audio prompts)
  - **Audio Synthesis:** Python microservice running open-source audio generation (AudioCraft / Stable Audio Open)
  - **Vocal Pipeline:** RVC (Retrieval-based Voice Conversion) for custom timbre training and vocal transfer

---

## Getting Started

### Quick Preview (Mobile or Desktop via Claude)
1. Copy the contents of `index.html`.
2. Paste it into a chat in **Claude** (on iOS or web) and ask it to render the HTML artifact to interact with the UI immediately.

### Local Setup
1. Clone this repository:
   ```bash
   git clone [https://github.com/your-username/ai-beat-studio.git](https://github.com/your-username/ai-beat-studio.git)
   cd ai-beat-studio
