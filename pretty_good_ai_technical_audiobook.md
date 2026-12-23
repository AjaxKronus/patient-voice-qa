# Building an AI Agent to Test an AI Agent

## Listening and interaction instructions

This is an architecture-focused technical audiobook for the Pretty Good AI patient simulator prototype. Narrate one chapter at a time in conversational English. In interactive mode, allow the listener to interrupt, ask questions, request examples, or challenge a design decision. Resume from the last topic when asked. In passive mode, read the narrative continuously. Do not read Markdown punctuation aloud.

Treat the architecture described here as the documented design, not proof that every feature has been implemented or tested. When discussing alternatives or possible improvements, distinguish them from existing capabilities. Do not invent source code, measured latency, test outcomes, or internal details of Pretty Good AI. The synthetic doctor schedule and receptionist integration are outside the current scope.

## Chapter 1 — The problem and the solution

Imagine a healthcare practice that uses an AI receptionist to answer incoming calls. Patients might want to make an appointment, ask about office hours, change an existing appointment, or speak to a human. Unlike a traditional application, where a button produces a predictable result, a voice agent must interpret natural language, handle interruptions, and maintain context over several conversational turns.

Testing such a system manually is expensive and difficult to repeat. A human tester may ask the same question differently each time. A receptionist may give different answers to equivalent requests. Even when the final answer is correct, the conversation might have been frustrating because the receptionist repeatedly interrupted the caller or asked for information that had already been provided.

The prototype addresses this problem by creating an artificial patient that can call an AI receptionist over the telephone. The patient is itself an AI agent, guided by a synthetic persona and a specific objective. It listens to the receptionist, interprets the response, and decides what to say next. The conversation can then be recorded, transcribed, and evaluated.

This is black-box testing. We are not attempting to inspect Pretty Good AI's internal prompts, models, databases, or implementation. We are evaluating its externally observable behavior through the same telephone interface that a patient would use. That distinction matters because the test can reveal a problem in the experience without necessarily identifying the internal component responsible for it.

The goal is not simply to automate dialing a number. It is to create repeatable, evidence-based conversational quality assurance. A useful test report should tell an engineer what the caller wanted, what happened, which expectation was not met, and where in the conversation the evidence appears.

## Chapter 2 — The end-to-end architecture

The documented design uses Python and LiveKit Agents to orchestrate the simulated patient. Deepgram provides speech recognition, GPT-4o mini provides conversational reasoning, Deepgram Aura provides speech synthesis, and Silero provides voice activity detection. LiveKit Cloud and Twilio SIP provide the connection to the telephone network. Synthetic patient personas are represented in JSON or YAML. A separate post-call evaluation process uses transcripts, recordings, deterministic checks, and an LLM-based assessment.

Think of the architecture as two distinct paths: the live conversation path and the offline evaluation path.

The live path begins when a test scenario is selected. The scenario describes the patient and the objective. The agent receives those instructions and initiates an outbound telephone call through the configured telephony connection. When the receptionist speaks, incoming audio is delivered to the agent. Speech recognition converts that audio into text. The language model interprets the text in the context of the patient persona and the conversation so far. The resulting response is converted back into audio and transmitted to the receptionist.

This cycle continues until the conversation reaches a defined ending, such as achieving the patient's goal, encountering a failure, or reaching a test timeout. Exact termination rules depend on the implementation.

The offline path begins with the evidence from the call. Rather than making the patient agent responsible for deciding whether its own test passed, a separate evaluation process examines the conversation. This separation is important: the patient should behave like a patient, while the evaluator should behave like a quality assurance analyst.

Python is a practical orchestration language because it has a mature ecosystem for asynchronous programming, AI integrations, and data processing. LiveKit Agents supplies a framework for connecting the audio and model components, reducing the amount of custom real-time media infrastructure needed.

The architecture deliberately avoids a database or dashboard for the initial prototype. A small test suite can be represented with local scenario files and structured results. This keeps the work focused on proving the core testing capability. A database becomes more valuable when multiple users, historical comparisons, or concurrent test execution introduce persistent state requirements.

One important distinction is between the control plane and the media plane. Selecting a scenario, initiating a call, and tracking its state are control activities. Streaming audio between participants is media transport. Keeping those responsibilities conceptually separate makes it easier to diagnose whether a problem concerns call setup, audio delivery, or conversational intelligence.

## Chapter 3 — How the voice pipeline works

A voice conversation is more demanding than a text conversation because timing matters. A technically correct answer that arrives after a long silence may still create a poor experience.

The first component is voice activity detection, or VAD. Silero VAD detects whether incoming audio contains speech. It helps the agent recognize when someone starts and stops speaking. VAD does not understand the meaning of the words, and a short pause does not necessarily mean the speaker has finished a thought. Turn detection may therefore require additional timing or semantic signals.

The second component is speech-to-text, or STT. Deepgram converts the receptionist's audio into text. Streaming recognition can produce partial transcripts before the speaker has finished. These partial results may change as more audio arrives. An agent must balance responsiveness against the risk of responding before the sentence is complete.

For example, suppose the receptionist says, “I can offer Tuesday morning, or, if that doesn't work, Thursday afternoon.” Responding immediately after the first phrase might cause the patient to miss the second option. Waiting too long, however, creates an unnatural pause. This is why turn-taking is a system-level concern rather than merely a speech recognition problem.

The third component is the language model. GPT-4o mini is the reasoning component in the documented design. It receives the conversation context and the patient's instructions, then generates the patient's next response. The rationale for a smaller model is that simulated patient conversations usually require focused reasoning rather than broad, complex analysis. A smaller model may offer favorable latency and cost, but the actual performance needs measurement.

The fourth component is text-to-speech, or TTS. Deepgram Aura converts the generated text into spoken audio. Streaming synthesis can begin playback before the complete response has been generated, depending on the integration. This can reduce perceived latency.

These components form a modular pipeline. The advantage is observability and replaceability. If the transcript is inaccurate, investigate speech recognition. If the text response is inappropriate, investigate the model or its instructions. If the text is correct but the speech sounds unnatural, investigate synthesis. The boundaries are not perfect, but they provide useful diagnostic starting points.

An alternative is a native real-time speech-to-speech model. Such a model may preserve more vocal information and simplify some aspects of interaction. It can also reduce the need to explicitly orchestrate separate recognition and synthesis services. The trade-off is that intermediate representations, component-level control, and independent evaluation may differ. Neither architecture is automatically superior; the choice depends on the testing objective and measured performance.

Interruptions deserve special attention. If the receptionist begins speaking while the patient is still talking, the agent may need to stop playback and listen. This behavior is called barge-in. Supporting it reliably requires coordination between speech detection, audio playback, and cancellation of ongoing model or synthesis work. The documented component choices make such coordination possible, but they do not prove that every interruption case is handled correctly in the current implementation.

Latency should also be measured carefully. A useful conversational metric is the time from the end of one participant's turn to the beginning of the other's response. Other useful measurements include speech recognition delay, model time to first token, synthesis time to first audio, and network transport delay. These stages can overlap, so their individual durations should not simply be added together without examining the actual timing. No measured latency results are assumed here.

## Chapter 4 — LiveKit, Twilio, and telephone calls

LiveKit and Twilio solve different parts of the connectivity problem. LiveKit provides real-time media infrastructure and an agent framework. Twilio provides programmable telephony and access to the public switched telephone network, or PSTN.

SIP stands for Session Initiation Protocol. It is primarily a signaling protocol used to establish, manage, and terminate communication sessions. SIP is not itself the audio codec or the entire media transport mechanism. Audio is commonly carried using RTP or a secured variant, depending on the configuration.

In the documented architecture, the patient agent participates in a LiveKit room. A configured outbound SIP connection enables the system to reach the receptionist's telephone number through the telephony provider. The telephone participant and the agent exchange audio through the media infrastructure.

Conceptually, the call lifecycle includes requesting the outbound call, establishing the telephone connection, exchanging audio, and terminating the session. Real systems must also handle ringing, busy signals, unanswered calls, voicemail, unexpected disconnections, and timeouts. The exact APIs and configuration used to handle those states are implementation details that should be checked against the source code before making specific claims.

Why use LiveKit rather than connecting every audio component directly to Twilio? LiveKit provides abstractions for real-time audio, participants, and agent orchestration. Direct integration through a telephony media streaming interface is also possible, but may require more custom handling of audio formats, streaming state, and playback coordination. The architectural choice favors using an existing framework rather than rebuilding that infrastructure for a prototype.

There is also an important testing benefit to using an actual telephone connection. It exercises the receptionist through its public-facing channel, including the effects of telephone audio quality and call handling. A direct text API test would be easier to execute, but would not test the same experience.

The corresponding disadvantage is that telephone tests introduce external dependencies. A failed call may reflect a provider outage, routing issue, or simulator malfunction rather than a receptionist defect. A good test harness must distinguish infrastructure failures from application behavior failures wherever the evidence allows.

## Chapter 5 — Synthetic patients and conversational testing

The documented plan includes fifteen synthetic patient scenarios and at least ten test calls. These are design targets, not a claim about the number of completed tests.

A patient persona should describe more than a name. It should contain a goal, relevant synthetic information, conversational characteristics, and expectations about the outcome. For example, one patient might be flexible about appointment times, while another might only be available in the afternoon. Another could ask the receptionist to repeat information because they did not understand the first response.

The language model should be given enough freedom to react naturally, but not so much freedom that it abandons the test objective. A completely scripted dialogue is repeatable but brittle: it may fail simply because the receptionist uses an unexpected phrase. A completely unconstrained agent is flexible but difficult to evaluate consistently. Persona-driven testing sits between these approaches.

Consider an illustrative scenario where the patient asks for an appointment and prefers afternoons. If the receptionist offers a morning appointment, the simulated patient should explain the preference and ask for alternatives. If the receptionist asks for the patient's name, the simulator should provide the synthetic name specified by the scenario. It should not invent real personal information or unexpectedly switch to a different objective.

This is where conversation state becomes important. The patient agent needs to retain what has already been said, which questions have been answered, and whether its goal has been achieved. The model's conversation history can provide this context in a simple prototype. More explicit state tracking could improve repeatability in a later version.

The tests should distinguish the patient's behavior from the expected receptionist behavior. If the simulator fails to communicate its objective clearly, it may be unfair to classify the receptionist's response as a defect. Likewise, if the receptionist provides an answer that cannot be independently verified, the evaluator should report that limitation rather than inventing a ground truth.

For the current scope, we are not supplying a synthetic doctor schedule to Pretty Good AI. Therefore, we cannot independently verify actual appointment inventory or whether a booking was persisted in its scheduling system. We can evaluate how the receptionist handles a request, asks clarifying questions, communicates options, and maintains context. Tests involving real booking actions should only be run against an authorized test environment or with explicit permission and appropriate safeguards.

## Chapter 6 — Evaluating an AI agent with another AI agent

The evaluation framework is arguably the most important part of the prototype. Generating realistic calls is useful, but the business value comes from converting those calls into reliable evidence.

The documented design combines deterministic checks with an LLM-as-a-judge approach. Deterministic checks are rules that can be evaluated consistently from available structured evidence. For example, did the call connect? Was a transcript produced? Did the call exceed a configured timeout? If the transcript contains speaker labels, did the expected participant speak? These checks do not require a language model to interpret meaning.

An LLM evaluator is useful for questions that require semantic judgment. Did the receptionist understand the patient's objective? Did it acknowledge a correction? Did it unnecessarily repeat a question? Did it communicate an appropriate next step? Different wording can convey the same meaning, so simple keyword matching is often insufficient.

The evaluator should receive the scenario, the expected observable behavior, and the transcript. It should return a structured assessment with evidence. An illustrative result might say that a context-retention check failed because the receptionist asked for the patient's name again after it had already been provided. The report should identify the relevant transcript turns rather than merely assign a low score.

An LLM judge is not automatically an objective source of truth. It can misinterpret a conversation, overlook evidence, or be influenced by the wording of its evaluation prompt. A strong evaluation design uses explicit criteria, examples, structured output, and an option to mark a result inconclusive. Human review of a sample of results can help calibrate the judge.

It is also important to evaluate the right evidence. A transcript can reveal repeated questions or misunderstood requests, but it may not reliably capture vocal tone, overlapping speech, or awkward pauses. Those properties require recordings, timestamps, or other audio-level signals. A transcript-only evaluator should not claim to have measured acoustic qualities it cannot observe.

A useful bug report would contain a scenario identifier, the expected behavior, the observed behavior, a relevant transcript excerpt, and a reference to the recording when available. Severity should reflect the impact of the issue rather than simply the evaluator's confidence. A failure to understand an appointment request may have a different impact from an awkward but harmless conversational pause.

Repeatability is another consideration. Because both conversational agents can produce variable responses, a single failed call may not establish a systematic defect. Repeating a scenario and recording the conditions can help distinguish intermittent behavior from a reproducible problem. Repetition also provides a basis for regression testing when the receptionist changes.

## Chapter 7 — Engineering decisions, limitations, and scaling

The central engineering decision is to prioritize a working black-box testing loop over infrastructure. Python, LiveKit, a modular voice pipeline, synthetic personas, and offline evaluation form a relatively small architecture that can demonstrate the core idea.

The modular voice stack is useful because it allows individual components to be changed and evaluated. It also introduces multiple service dependencies and potentially more integration complexity than a unified speech-to-speech system. That trade-off should be acknowledged rather than presenting modularity as an unconditional advantage.

A file-based approach keeps the prototype simple. If the system later runs hundreds of calls, a scheduler or job queue could manage execution, a database could track scenarios and results, and object storage could retain recordings. A dashboard could show failure categories and trends. Those are possible production extensions, not features claimed to exist today.

Concurrency would introduce additional concerns: telephony limits, model provider rate limits, per-call isolation, retry behavior, and cost control. Tests should not overwhelm a target system or place unauthorized calls. Recordings and transcripts should be handled with appropriate consent, access restrictions, and retention policies, even when the simulated patient information is fictional.

A further improvement would be a controlled mock receptionist with known responses. That would help test the patient simulator and evaluator themselves before attributing problems to an external receptionist. For example, a mock could deliberately repeat a question, and the evaluator could be checked to see whether it detects the issue. This would establish confidence in the testing harness without requiring access to Pretty Good AI's internal systems.

The prototype's current architectural boundary is clear: it can be designed to observe and assess a voice interaction, but it cannot establish the correctness of internal scheduling data or backend actions without independent evidence. This is not a weakness unique to this project. It is a fundamental limitation of black-box testing when the underlying state is inaccessible.

The value of the project is the combination of real-time conversational engineering and automated quality assurance. It treats a voice agent as a system that can be exercised through realistic interactions, evaluated against explicit expectations, and improved using evidence rather than anecdotal feedback.

## Interactive discussion and interview reference

Use these questions only when the listener requests interview practice or deeper discussion. Ask one at a time, wait for the answer, and provide constructive feedback grounded in the design.

- What makes testing a conversational AI different from testing a conventional web application?
- Walk through the audio and control flow from the moment a call is initiated until it ends.
- What is the difference between VAD, speech recognition, and turn detection?
- Why choose a modular STT–LLM–TTS pipeline instead of a native speech-to-speech model?
- What does SIP do, and how does it differ from media transport?
- How would you distinguish a telephony failure from a receptionist defect?
- How do patient personas balance natural conversation and repeatable testing?
- What can deterministic checks establish that an LLM judge cannot, and vice versa?
- How would you validate the evaluator itself?
- What can you legitimately conclude about appointment scheduling without access to the underlying schedule?
- What changes would you make to run hundreds of tests safely?

When the listener asks about a specific implementation detail not documented here, explain the general engineering approach and identify what would need to be verified in the repository. Do not turn a plausible design choice into a claim about implemented code.
