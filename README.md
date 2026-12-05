# Patient Voice QA

This prototype includes an offline scenario checker and a browser-based voice pipeline. The scenario checker evaluates 15 synthetic patient–receptionist fixtures. The browser pilot runs a mock receptionist through LiveKit Agents.

## Run the offline checks

Use Python 3.12. No provider credentials are needed.

```powershell
python qa.py
```

This writes `mock-report.md` and exits nonzero if any fixture's result differs from its expected outcome. Three fixtures intentionally contain replies that fail their checks. Phrase matching can miss equivalent wording or accept a misleading reply that contains an expected phrase.

## Run the browser pilot

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python qa.py --check-config
python browser_test_agent.py download-files
python browser_test_agent.py dev
```

Fill in the LiveKit and Deepgram settings in `.env` before running the configuration check. Dispatch the registered agent `patient-voice-qa-test` to a LiveKit room and connect a browser client to the same room. The configuration check only reports whether the variables are present.

The browser pilot plays a fictional receptionist. The current code contains no outbound SIP patient caller, telephone recordings, or live-call findings. The SIP variables in the example are reserved for future wiring.

See [Architecture](ARCHITECTURE.md) for the pipeline and fixture design.
