"""Agent configuration schema, JSON loader, and provider preset registry."""
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path

PROVIDER_PRESETS = {
    "balanced": {
        "stt": "deepgram/nova-3",
        "llm": "openai/gpt-4o-mini",
        "tts": "cartesia/sonic-2",
        "required_env": ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET", "DEEPGRAM_API_KEY", "OPENAI_API_KEY", "CARTESIA_API_KEY"],
    },
    "realtime-openai": {
        "stt": "realtime",
        "llm": "openai/gpt-4o-realtime-preview",
        "tts": "realtime",
        "required_env": ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET", "OPENAI_API_KEY"],
    },
    "gemini-live": {
        "stt": "realtime",
        "llm": "google/gemini-2.5-flash",
        "tts": "realtime",
        "required_env": ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET", "GOOGLE_API_KEY"],
    },
    "local-ollama": {
        "stt": "whisper-local",
        "llm": "ollama/llama3.2",
        "tts": "kokoro-local",
        "required_env": ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"],
    },
}


@dataclass
class AgentProfile:
    name: str
    greeting: str
    instructions: str
    preset: str = "balanced"
    language: str = "en"
    max_turn_latency_ms: int = 1200
    allow_interruptions: bool = True
    mcp_servers: list = field(default_factory=list)
    tags: list = field(default_factory=list)

    def validate(self) -> list:
        errors = []
        if not self.name.strip():
            errors.append("name must be non-empty")
        if not self.instructions.strip():
            errors.append("instructions must be non-empty")
        if self.preset not in PROVIDER_PRESETS:
            errors.append(f"unknown preset '{self.preset}' (valid: {sorted(PROVIDER_PRESETS)})")
        if self.max_turn_latency_ms < 100:
            errors.append("max_turn_latency_ms must be >= 100")
        for url in self.mcp_servers:
            if not (str(url).startswith("http://") or str(url).startswith("https://") or str(url).startswith("stdio:")):
                errors.append(f"invalid MCP server URI: {url}")
        return errors

    def to_dict(self) -> dict:
        return asdict(self)


def load_profile(path: Path) -> AgentProfile:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    prof = AgentProfile(**data)
    errs = prof.validate()
    if errs:
        raise ValueError("Invalid agent profile: " + "; ".join(errs))
    return prof
