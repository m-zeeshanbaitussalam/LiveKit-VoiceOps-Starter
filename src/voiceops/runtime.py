"""LiveKit Agents entrypoint builder (uses livekit-agents SDK when installed)."""
from pathlib import Path
from .config import PROVIDER_PRESETS, load_profile


def build_agent_script(profile_path: Path) -> str:
    prof = load_profile(profile_path)
    preset = PROVIDER_PRESETS[prof.preset]
    return f'''"""Auto-generated LiveKit voice agent for {prof.name} (preset: {prof.preset})."""
from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli, metrics

load_dotenv()

INSTRUCTIONS = {prof.instructions!r}
GREETING = {prof.greeting!r}


class VoiceOpsAgent(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)

    async def on_enter(self) -> None:
        self.session.generate_reply(instructions=f"Say: {{GREETING}}")


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    await ctx.connect()
    session = AgentSession(
        # Preset '{prof.preset}': STT={preset['stt']} | LLM={preset['llm']} | TTS={preset['tts']}
        allow_interruptions={prof.allow_interruptions!r},
    )
    await session.start(agent=VoiceOpsAgent(), room=ctx.room)


if __name__ == "__main__":
    cli.run_app(server)
'''
