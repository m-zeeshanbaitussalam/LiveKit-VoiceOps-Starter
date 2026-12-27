"""Turn-latency and session telemetry tracker for voice AI agents."""
from dataclasses import dataclass, field
import json
from pathlib import Path
import time


@dataclass
class TurnMetric:
    turn_id: int
    stt_ms: float
    llm_ttft_ms: float
    tts_ttfb_ms: float
    timestamp: float = field(default_factory=time.time)

    @property
    def total_ms(self) -> float:
        return round(self.stt_ms + self.llm_ttft_ms + self.tts_ttfb_ms, 2)


def _percentile(values: list, pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return round(float(ordered[idx]), 2)


class SessionTelemetry:
    def __init__(self, agent_name: str, sla_ms: int = 1200):
        self.agent_name = agent_name
        self.sla_ms = sla_ms
        self.turns = []

    def record(self, stt_ms: float, llm_ttft_ms: float, tts_ttfb_ms: float) -> TurnMetric:
        m = TurnMetric(len(self.turns) + 1, float(stt_ms), float(llm_ttft_ms), float(tts_ttfb_ms))
        self.turns.append(m)
        return m

    def summary(self) -> dict:
        totals = [t.total_ms for t in self.turns]
        breaches = sum(1 for v in totals if v > self.sla_ms)
        return {
            "agent": self.agent_name,
            "turns": len(totals),
            "sla_ms": self.sla_ms,
            "sla_breaches": breaches,
            "p50_ms": _percentile(totals, 50),
            "p95_ms": _percentile(totals, 95),
            "max_ms": round(max(totals), 2) if totals else 0.0,
            "avg_stt_ms": round(sum(t.stt_ms for t in self.turns) / len(totals), 2) if totals else 0.0,
            "avg_llm_ttft_ms": round(sum(t.llm_ttft_ms for t in self.turns) / len(totals), 2) if totals else 0.0,
            "avg_tts_ttfb_ms": round(sum(t.tts_ttfb_ms for t in self.turns) / len(totals), 2) if totals else 0.0,
        }

    def export_json(self, path: Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.summary(), indent=2) + "\n", encoding="utf-8")
        return p
