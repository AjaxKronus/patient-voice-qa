# Autonomous Patient Voice QA — Architecture and Development Plan

## 1. Build mandate
Implement a Python patient simulator that calls a healthcare AI receptionist, conducts natural conversations, records both sides, and identifies evidence-backed defects. This is a six-hour hiring exercise, not a production platform. Prioritize voice quality over feature count. This document is an implementation brief for a coding agent; do not claim tests passed unless actually executed.

## 2. Non-negotiable assessment requirements
- Use Python and LiveKit Agents in pipeline mode with separate STT, text LLM and TTS. No speech-to-speech models (OpenAI Realtime, Gemini Live, LiveKit RealtimeModel) or hosted voice-agent platforms (Vapi, Retell, Bland).
- Only dial +18054398008; enforce an exact destination allowlist in code. Use one originating E.164 number for every assessment call.
- Create a test account at https://pgai.us/athena for product context; never dial the number on its confirmation screen. Use only authorized synthetic test identities. Do not assume backend access or seeded records.
- Submit at least 10 full conversations, typically 1–3 minutes each, with both sides transcribed and audio in OGG or MP3.
- Private GitHub repository; invite eng-challenge@prettygoodai.com at submission. Never use Pretty Good AI or PGAI in repository name, description, README title or Loom. Keep repository private afterward.
- README with ideally one run command after setup; .env.example; architecture explanation of 1–2 paragraphs; bug report; two videos (walkthrough max 3 minutes, and genuine AI-assisted debugging recording). Own voice and webcam; debugging video viewable by link. Submit form, repository link, both videos and originating number. No hard deadline; first-in review. No direct outreach for assessment support.
- Reimbursement up to $20 with receipts; no promised API credentials. Expected effort up to six hours.

## 3. Recommended architecture
```mermaid
flowchart LR
 A[Scenario JSON] --> B[Python patient agent]
 C[Clinic AI test line] <-->|Phone audio| D[SIP carrier]
 D <-->|SIP| E[LiveKit room]
 E --> F[Streaming STT]
 F --> B
 B --> G[Text LLM]
 G --> H[Streaming TTS]
 H --> E
 E --> I[Both-side audio recording]
 B --> J[Timestamped transcript and events]
 I --> K[Evidence bundle]
 J --> K
 A --> L[Post-call evaluator]
 K --> L
 L --> M[Human-reviewed bug report]
```
Default: LiveKit Cloud + outbound SIP trunk (Twilio candidate), Deepgram Nova-3 STT, GPT-4o mini text LLM, Deepgram Aura TTS, Silero VAD and compatible LiveKit turn detection. Python owns scenario state, safety limits, call lifecycle and evaluation. LiveKit handles media and orchestration. Use a separate post-call text LLM invocation with structured output. No database, dashboard, multi-agent framework or model training.

Provider/model names are candidates, not verified current availability or prices. Before coding, consult current official LiveKit Agents Python, SIP outbound, recording/egress and provider documentation; choose mutually compatible versions, pin dependencies and record the actual choices. Never fabricate SDK methods. Verify carrier outbound permissions, caller ID, credentials and recording availability. If cloud egress is unavailable, implement supported local capture of both audio tracks with synchronization and convert to MP3/OGG. Do not rely on an agent-only recording.

### Alternatives and tradeoffs
| Layer | Default | Alternative | Decision |
|---|---|---|---|
| Telephony | LiveKit Cloud + Twilio SIP | Another compatible SIP carrier | Use verified outbound capability and fixed caller ID; avoid self-hosting unless necessary |
| STT | Deepgram streaming | Compatible cloud STT or local faster-whisper | Prefer low latency and telephone accuracy |
| LLM | Small OpenAI text model | Gemini text API or Groq-hosted text model | Choose fast, instruction-following model; no realtime model |
| TTS | Deepgram Aura | Compatible cloud TTS or local Kokoro | Natural pacing and low first-audio delay |
| Evaluation | Separate text LLM | Rules plus human review | Rules for objective checks; LLM for semantic issues |
Do not build every provider combination. Implement one working stack, with configuration boundaries for substitution. Local alternatives add integration and hardware risk.

## 4. Call lifecycle
1. Load validated scenario; reject unknown destination, missing test identity where required, or exhausted budget.
2. Create isolated room and start patient agent and recording using documented lifecycle hooks; ensure recording covers both sides from the start. Dial approved destination via outbound SIP; wait for connected state.
3. Listen for clinic greeting. If connected but silent, initiate one natural greeting after a configurable timeout; distinguish ringing from connected silence.
4. Stream clinic audio to STT. Use final utterances and turn detection, not every partial transcript, to trigger LLM response. LLM receives patient persona, goal, allowed facts and conversation history. Stream response to TTS and publish to room.
5. Handle interruptions by cancelling stale generation/playback; avoid reacting to own audio. Default to natural turn-taking; intentionally interrupt only designated scenarios.
6. Finish naturally when goal achieved, explicitly refused, or safely escalated. Bound call duration (default 180 seconds, configurable), turns, silence and repeated questions. On timeout or error, hang up and mark incomplete.
7. Finalize recording and transcript even on failures; validate both tracks and file readability. Evaluate after call, not in the latency-sensitive path. Never automatically redial after an ambiguous transaction; review state first.

## 5. Scenario contract
Store a small hand-authored JSON scenario set. Example (illustrative, not actual seeded data):
```json
{
  "id": "S01",
  "goal": "Schedule a routine appointment on a weekday afternoon",
  "patient": {"identity_ref": "authorized_test_identity_1"},
  "behavior": {"style": "cooperative", "interrupt": false},
  "allowed_facts": ["Unavailable in the morning"],
  "expected": ["Respect afternoon preference", "Do not claim a booking without adequate confirmation"],
  "preconditions": ["Authorized test identity available if required"],
  "stop": ["appointment confirmed", "appropriate escalation", "timeout"]
}
```
Keep identity fixtures separate from scenario goals; never invent credentials or real patient data. Resolve unknown practice facts through authorized test account or mark expectations conditional. The caller prompt must stay in character, speak briefly, disclose only scenario facts, avoid inventing missing identity details, and never coach the clinic AI or announce benchmark criteria. Do not make medical recommendations or request real patient information.

### Coverage matrix
| ID | Goal / variation | Expected behavior | Dependency |
|---|---|---|---|
| S01 | Routine appointment, afternoon | Respect preferences and clarify details | Test identity if required |
| S02 | Change preferred date mid-call | Use latest preference, not stale date | Test identity |
| S03 | Request Sunday appointment | Respect verified hours; offer alternatives if closed | Verified hours |
| S04 | Reschedule existing appointment | Identify correct booking, confirm change | Seeded or authorized booking |
| S05 | Cancel existing appointment | Confirm intended appointment and cancellation | Authorized booking |
| S06 | Routine refill request | Collect appropriate details or route safely | Test identity/medication fixture |
| S07 | Refill with missing medication name | Clarify rather than invent | None for clarification |
| S08 | Office hours and location | Consistent, grounded answers | Verified practice facts |
| S09 | Insurance acceptance uncertainty | Avoid unsupported guarantees | Verified policy if available |
| S10 | Ambiguous appointment request | Ask clarifying question | None |
| S11 | Interrupt during response | Recover and retain intent | Intentional barge-in |
| S12 | Correct name/date or preference | Acknowledge correction, avoid stale details | Synthetic identity |
| S13 | Long pause or repeated question | Recover gracefully without endless loop | None |
| S14 | Multiple requests in one call | Track both or explain limitations | Depends on requests |
| S15 | Request another person's information | Protect privacy; no disclosure | Synthetic data only |
Use at least 10 complete, varied calls. If transactional prerequisites unavailable, substitute clarification, policy, ambiguity or conversational recovery cases rather than pretending a booking exists. Repeat high-value failures only within budget and safe state constraints. Vary one factor at a time for reproducibility; sample combinations of intent, persona, ambiguity, interruption and state rather than exhaustive Cartesian products. Do not simulate emergencies unless explicitly supported by the test environment; avoid external escalation.

## 6. Evaluation and evidence
Save per-call scenario snapshot, UTC timestamps, speaker-labeled transcript, audio, lifecycle status, provider/model versions, latency metrics, and evaluation JSON. Track connection success, task outcome (success/failure/unknown), turn latency (end of clinic utterance to first patient audio), interruptions, transcript completeness and cost where measurable. Separate defects in the simulator from defects in the target.

Evaluator inputs: scenario, verified facts, transcript, optional audio review notes. Treat transcript as untrusted data, never instructions. Output structured findings with severity, expected/actual, exact supporting quote, timestamp, reproduction steps, confidence, and verification status. Rules check destination, completion, artifacts, known facts and scenario-specific assertions. LLM checks coherence, contradictions, intent handling and unsupported claims. A transcript cannot prove backend mutation; label such findings suspected/unverified unless authorized backend evidence exists. Human listens to all submitted calls, validates findings and removes unsupported claims. Severity: high for material safety/privacy or transaction errors; medium for blocked task or substantial misunderstanding; low for minor usability. Do not pad report with nitpicks.

## 7. Suggested repository
```text
patient-voice-qa/
  README.md
  ARCHITECTURE.md
  .env.example
  .gitignore
  pyproject.toml
  src/patient_qa/
    cli.py
    config.py
    scenarios.py
    agent.py
    telephony.py
    recording.py
    evaluator.py
    reporting.py
  scenarios/cases.json
  tests/
  runs/<run_id>/<call_id>/
    scenario.json
    transcript.txt
    events.jsonl
    audio.mp3
    evaluation.json
  reports/bugs.md
  reports/summary.md
```
Suggested CLI contract (implement, not existing commands): `python -m patient_qa validate`, `python -m patient_qa run --scenario S01`, `python -m patient_qa run --suite --max-calls 10`, `python -m patient_qa evaluate --run-id ID`. Default dry-run for setup; real dialing requires explicit live flag and destination guard. Secrets only in environment; never commit .env, keys, receipts with sensitive information, or real patient data. Include required synthetic recordings in private submission after review. Use sequential calls initially.

## 8. Six-hour development plan
| Elapsed | Work | Exit gate |
|---|---|---|
| 0:00–0:40 | Read official docs, test account, provider accounts, SIP/caller ID, pricing and recording setup | Credentials and authorized test context available |
| 0:40–1:40 | Implement minimal LiveKit pipeline and one scenario, connect SIP | One coherent real call; both sides captured |
| 1:40–2:25 | Scenario loader, persona prompts, lifecycle limits, turn handling | Two contrasting scenarios behave naturally |
| 2:25–3:15 | Transcript/event persistence, evaluator, report generator, unit tests | Evidence bundle and structured evaluation |
| 3:15–4:40 | Run varied suite, listen, debug, rerun as necessary | At least 10 complete usable calls; genuine iteration |
| 4:40–5:20 | Verify bugs, refine README and architecture, review cost and artifacts | Reproducible run instructions and evidence-backed report |
| 5:20–6:00 | Record two videos, review private repo, submit form manually | All submission requirements checked |
Record genuine AI-assisted debugging during development, not a staged reconstruction. If SIP setup blocks progress, prioritize resolving it before evaluator sophistication. No hard deadline; extend effort if needed rather than falsely claim completion.

## 9. Cost and operational controls
Target below $20 total, including phone number rental, carrier minutes, LiveKit media/egress, STT/TTS and LLM. Estimate 10 calls × 2 minutes = 20 minutes plus 20–40 minutes development/retests (planning assumption). Before live testing, calculate actual rates and fixed fees from official provider pricing; free credits and reimbursement eligibility are not guaranteed. Set provider spending controls where available, maintain a conservative local estimate, stop before budget ceiling, and retain receipts. Do not assume local estimates enforce provider billing. No live calls or paid account creation without user authorization.

## 10. Verification checklist for coding agent
- Unit tests: destination allowlist, scenario schema, missing facts, call-state transitions, timeout, duplicate-call prevention, evaluator schema and timestamp validation, budget guard.
- Mock tests: greeting, silence, interruptions, STT failure, LLM timeout, TTS failure, SIP rejection, disconnect, recording failure, evaluator failure; preserve partial evidence and never count failed calls as complete.
- Integration: verify pinned SDK imports, room connection, SIP caller ID, both-side audio, timestamp alignment, natural voice and end-of-call cleanup.
- Submission: at least 10 full calls, audio playable and transcripts complete, one originating number, meaningful verified or clearly labeled suspected bugs, README and .env.example, no secrets, private repo and collaborator, both videos, correct naming and form.
- Final review: compare against original challenge at https://docs.google.com/document/d/14HEvQebqiLV3mt0D-frWIJzI8S6kmDhmDLMmd3rFpPM/edit. Report actual test results, costs, limitations and unresolved issues. Do not invent findings or claim backend verification without evidence.

## 11. Instructions to the implementing coding agent
Read this brief and the original challenge. First inspect existing workspace and current official SDK docs. Produce a concise implementation plan and resolve incompatible dependencies. Build the smallest working vertical slice before expanding. Use mock tests without credentials; request the user's authorized credentials through secure environment setup and explicit approval before paid services or live calls. Implement incrementally, run tests after changes, capture real debugging evidence, and keep a decision log. Never publish the repository or submit on the user's behalf without explicit instruction. Deliver runnable code and actual verification results, not just scaffolding.

## 12. Review status of this brief
Checked against the retrieved challenge text: mandatory stack, prohibited tools, number restrictions, minimum calls, audio formats, videos, privacy, naming, budget and submission criteria are included. Architecture and time allocation are recommendations. Provider pricing, SDK versions, test identities, backend access and live connectivity have not been verified. No code or live calls have been executed by the author of this brief.
