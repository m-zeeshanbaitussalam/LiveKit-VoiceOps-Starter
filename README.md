# LiveKit VoiceOps Starter

<p align="center"><img src="assets/social_preview.png" alt="LiveKit-VoiceOps-Starter banner" width="100%" /></p>

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Built for LiveKit Agents](https://img.shields.io/badge/LiveKit-Agents-00b894)](https://github.com/livekit/agents)

**Config-driven production starter, provider preset registry, turn-latency SLA telemetry, and offline validator** for [livekit/agents](https://github.com/livekit/agents) — authored by **Muhammad Zeeshan**.

## Architecture

```mermaid
flowchart LR
    P["profiles/*.json"] --> V["voiceops validate"]
    V --> G["voiceops generate -> agent_worker.py"]
    G --> LK["LiveKit Agents Server (WebRTC / SIP)"]
    LK --> T["SessionTelemetry (p50 / p95 / SLA breaches)"]
```

## Features
- **JSON-driven Agent Profiles:** Define name, greeting, voice instructions, MCP servers, interruption mode, and SLA latency target declaratively.
- **4 Provider Presets:** `balanced` (Deepgram + OpenAI + Cartesia), `realtime-openai`, `gemini-live`, and `local-ollama`.
- **Turn-Latency Telemetry:** Tracks `STT + LLM TTFT + TTS TTFB`, computes `p50`/`p95`/`max` and SLA breaches, and exports JSON summaries.
- **Code Generator & Docker Ready:** Generates clean LiveKit Agents worker files following the latest `AgentServer` / `AgentSession` API.
- **Zero-dependency core:** Validate profiles, simulate SLA telemetry, and run tests without API keys!

## Quick Start

```bash
pip install -e .
voiceops presets
voiceops validate profiles/support_agent.json
voiceops generate profiles/support_agent.json --out agent_worker.py
voiceops sim-telemetry --sla-ms 1200
```

To run live with WebRTC/audio:
```bash
pip install -e ".[livekit]"
cp .env.example .env
python agent_worker.py dev
```

## Attribution
Original toolkit by **Muhammad Zeeshan** (MIT). Built to complement [livekit/agents](https://github.com/livekit/agents) (Apache-2.0) — no upstream source code is redistributed. See [NOTICE.md](NOTICE.md).
