from pathlib import Path

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentServer, AgentSession, inference
from livekit.plugins import deepgram, silero

load_dotenv(Path(__file__).with_name(".env"))
server = AgentServer()


@server.rtc_session(agent_name="patient-voice-qa-test")
async def browser_test(ctx: agents.JobContext):
    session = AgentSession(
        stt=deepgram.STT(model="nova-3", language="en"),
        llm=inference.LLM(model="google/gemma-4-31b-it"),
        tts=deepgram.TTS(model="aura-2-thalia-en"),
        vad=silero.VAD.load(),
    )
    await session.start(
        room=ctx.room,
        agent=Agent(instructions=(
            "You are a mock receptionist in a fictional clinic. "
            "If the caller asks to reschedule for Friday, ask what time on Friday works. "
            "Keep replies short. Never claim to have changed an appointment."
        )),
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
