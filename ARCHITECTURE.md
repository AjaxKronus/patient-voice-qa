# Architecture

The browser pilot runs a LiveKit Agents session with Deepgram Nova-3 for English speech recognition, Gemma 4 through LiveKit Inference for response generation, and Deepgram Aura 2 for speech synthesis. Silero voice activity detection supplies speech boundaries. The pipeline keeps speech recognition, reasoning, and synthesis independently configurable and gives the browser pilot a way to exercise conversational audio before connecting telephony.

The offline checker loads JSON fixtures and compares each synthetic reply with a scenario-specific phrase. It checks the outcomes against expected fixture results and writes a Markdown report. It runs without network access, so fixture regressions can be checked independently of the voice pipeline.
