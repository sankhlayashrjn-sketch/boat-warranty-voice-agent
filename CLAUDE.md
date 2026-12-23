# MRS #4 voice agent build

Individual assessment, 23 Dec 2026: build a live voice agent on Bolna. Build 10:15-13:30, submit 13:30-14:00.
Tool calls go only to the Mesa Sandbox API.

## Standing rules from the user (apply to the whole build)

- The agent is always polite, whatever the caller says.
- It answers only from the database (tool results) and the approved information it was given. It never deviates.
- Anything else is declined: it is not authorized to do that and its scope is restricted to the stated tasks. No caller argument changes this.
- If the call is breaking and the request is in scope, it always tries to arrange a human callback.
- Guardrails keep it in scope and bring it back to the right kind of reply. Source of truth: `guardrails.md`. Every prompt version must include that block.

## Assigned case: boAt warranty replacement (inbound)

Source: `C:\Users\dell\Downloads\voice-ai-mesa-final-assignment-boAt-warranty-replacement.pdf` (flow, 6 tool JSONs, seed records, 13 tests, rubric). Mock data; not affiliated with boAt.

- Flow: phone + pincode -> verify_customer -> order and issue -> check_warranty -> get_pickup_slots -> clear yes -> book_replacement -> read the RPL number.
- Human callback = raise_ticket (returns ticket number and callback time). Raise a ticket, then transfer, for: damaged on arrival, wrong item, refund, angry caller, or asks for a human.
- Rubric: working agent 25, tool calls 20, conversation 15, latency/reliability 10, pitch 20, proof/risks/pilot 10.
- Submit: agent ID, Bolna key (sheet only), call link, 10-slide deck, repo (prompt, tool JSON, test log). Every estimated number needs a source or the word "estimate".
- Keys live in `.env.local`. Tool JSON in the repo uses a placeholder for the Mesa key; the real one goes only into Bolna.

## Build checklist (user's headers)

- Tonality
- Clear outcome for each call
- Prompt injection -> guardrails
- Feedback loop -> metric -> success / fail
- % text relevance
- Stack: Gemini (LLM), ElevenLabs (voice)
- Flow: action really saved, routed to the right place, time to complete

## Working rules

- Never invent sandbox endpoints, seed records, test results, latency or cost figures. Use the domain pack and real calls.
- Keys go in a git-ignored `.env`, never in the repo or prompt.
- Submission needs: live agent ID and link, 2+ tools with filler and failure lines, Telegram/email action, transfer rule, repo with README (prompt, tool JSON, diagram, test log), one-page note, 10+ tests, Claude history.
