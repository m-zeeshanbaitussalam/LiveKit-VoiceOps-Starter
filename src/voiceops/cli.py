"""CLI for LiveKit VoiceOps Starter."""
import argparse
import json
import os
from pathlib import Path

from .config import PROVIDER_PRESETS, load_profile
from .runtime import build_agent_script
from .telemetry import SessionTelemetry


def main(argv=None):
    parser = argparse.ArgumentParser(description="Config-driven LiveKit voice agent starter & telemetry kit.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("presets", help="List built-in STT/LLM/TTS provider presets.")

    p_val = sub.add_parser("validate", help="Validate an agent profile JSON and check required env vars.")
    p_val.add_argument("profile", type=Path)

    p_gen = sub.add_parser("generate", help="Generate a ready-to-run LiveKit agent worker .py file.")
    p_gen.add_argument("profile", type=Path)
    p_gen.add_argument("--out", type=Path, default=Path("agent_worker.py"))

    p_sim = sub.add_parser("sim-telemetry", help="Run a local offline latency SLA simulation.")
    p_sim.add_argument("--sla-ms", type=int, default=1200)

    args = parser.parse_args(argv)
    if args.cmd == "presets":
        print(json.dumps(PROVIDER_PRESETS, indent=2))
    elif args.cmd == "validate":
        prof = load_profile(args.profile)
        req = PROVIDER_PRESETS[prof.preset]["required_env"]
        missing = [k for k in req if not os.environ.get(k)]
        print(json.dumps({"profile": prof.name, "preset": prof.preset, "valid": True, "missing_env": missing}, indent=2))
    elif args.cmd == "generate":
        code = build_agent_script(args.profile)
        args.out.write_text(code, encoding="utf-8")
        print(f"Generated {args.out}")
    elif args.cmd == "sim-telemetry":
        tel = SessionTelemetry("demo-agent", sla_ms=args.sla_ms)
        for s, l, t in [(180, 320, 210), (220, 410, 240), (195, 580, 390), (170, 290, 185), (260, 690, 340)]:
            tel.record(s, l, t)
        print(json.dumps(tel.summary(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
