# One-page note: boAt warranty replacement agent

Every number below is either measured (with its source) or marked **estimate**.

**What is in this folder (repo):**

| Item | Where |
|---|---|
| Prompt (live in Bolna) | [agent/prompt.md](../agent/prompt.md) |
| Guardrails block | [guardrails.md](../guardrails.md) |
| Tool JSON (6 tools, Mesa key replaced by a placeholder) | [agent/tools/](../agent/tools/) |
| Test log (13 brief tests) | [tests/test-log.md](../tests/test-log.md) |
| Evals and live voice-call fixes | [evals/results.md](../evals/results.md), [evals/evals.md](../evals/evals.md) |
| Setup, flow diagram, Bolna settings | [README.md](../README.md) |

Live agent: Bolna agent ID `de1bff60-42ae-4bf0-8386-7fb063d28836`, "Riya", English and Hinglish, Gemini 3.7 Flash + ElevenLabs + Deepgram Flux.

## 1. Latency per turn

| Measure | Value | Source |
|---|---|---|
| Median reply time per turn (text chat) | 1.8 s | Bolna execution logs, LLM time for the 11 turns of one Hinglish booking (23 Dec) |
| Worst reply time per turn (text chat) | 4.5 s | Same |
| Language check added each turn | 0.26 to 0.32 s | Same logs, `llm_language_switch` step (now switches only when the caller asks) |
| Reply time on a voice call | 2 to 4 s per turn, worst 10 s when a language switch cancelled a reply | Bolna execution log, web call at 12:44, 23 Dec (before the end-of-turn wait was cut from 3 s to 1 s) |
| raise_ticket tool call | 430 ms | Bolna transcript, test 11 (chat) |
| Sandbox look-ups (direct, from a laptop in India) | 0.20 to 0.88 s | curl timings, 23 Dec |
| Slow test record (9200000450) | about 4.8 s | curl timing; the agent waited and continued (test 12) |

**Where the time goes:** STT end of turn, then the LLM's first token, then the first TTS audio, plus any tool call. A filler line covers each tool call so the caller never hears 3 seconds or more of silence.
**Against the 1.5 s target:** the text median of 1.8 s is already above it. To cut it: shorten the prompt (each turn resent about 4,600 input tokens when measured; it is longer now). Language now switches only when the caller asks; the prompt makes Riya reply in the caller's language each turn, so automatic switches (which cancelled replies and played a hand-in line) are avoided. The end-of-turn wait is now at most 1 s (threshold 0.8); at 3 s it added the delay callers noticed on voice calls.
**If a provider fails:** Bolna supports fallback LLM, STT and TTS providers. If the sandbox fails, the agent retries once and then raises a ticket for a callback (test 13).

## 2. Cost per call

| Item | Value | Source |
|---|---|---|
| Bolna rate for this agent (Gemini 3.7 Flash, ElevenLabs, Deepgram, India routing) | $0.06 per minute, all in | Bolna agent page, "Cost per min" |
| Typical call length | 3 minutes (**estimate**: verify, fault, slot, confirm) | |
| Cost per call | about $0.18, or about ₹15 at ₹85/$ (**estimate**) | $0.06 × 3 min |
| Text-chat test runs (12 runs) | $0.17 in total, $0.005 to $0.033 each | Bolna Call History |

## 3. Business case

- **Buyer:** the Head of Customer Support or CX at boAt. Their budget is support cost per ticket, and their scorecard is first-call resolution and CSAT.
- **Problem:** every warranty call repeats the same four checks: who is calling, which order, whether it's under warranty, and when a courier can pick it up. The agent does all four and books the pickup in one call.
- **Call volume:** boAt sold 34M+ units in India in FY25 (Business Standard, coverage of the Oct 2025 updated DRHP). If 2% lead to a warranty call, that is about 57,000 calls a month (**estimate**).
- **Human cost per call:** about ₹210 or more. Indian BPO voice seats cost ₹35–55 per connected minute fully loaded (Caller.Digital, a vendor source; low end used) × a 6-minute call (**estimate**). Cross-check: Exotel puts human calls at $7–12 and AI calls at $0.40–0.65 (cited by MyOperator).
- **Spend today:** about ₹1.2 crore a month (**estimate**: 57,000 × ₹210).
- **AI cost per call:** about ₹15 (Bolna's measured $0.06/min × 3 min (**estimate**) × ₹85/$).
- **Saving:** about ₹195 for each call Riya fully handles. At 70% of 57,000 calls that is about **₹77.8 lakh a month** (**estimate**). Even at 50%, it is over ₹55 lakh a month. The rest go to people with a ticket and summary already prepared, which also shortens those calls.
- **Payback:** about ₹5 lakh setup (integration, testing, pilot running; **estimate**) ÷ about ₹7.8 lakh a month saved on 10% of calls = about 3 weeks, inside the pilot (**estimate**).
- **Pilot (4 weeks):** week 1, connect to boAt's order and warranty systems and run every test on real lines; weeks 2–4, route 10% of warranty calls (about 5,700 a month, **estimate**) to the agent. **Go** if at least 65% of calls finish with a replacement or ticket number, there are 0 bookings without a yes, CSAT is no lower than human calls, and median turn latency is under 1.5 s. Otherwise, **no-go** or fix and rerun.
- **Top risks and how the agent controls them:**
  1. Wrong booking. The agent reads back the details and books only on a clear yes; a server-side duplicate check is still needed.
  2. Invented answers. The agent uses only tool data and a fixed refusal line, and temperature is 0.2.
  3. Data leaks. Nothing is shared before the phone number and pincode are verified, and the agent never says which detail was wrong.
- **Sources:** [Business Standard](https://www.business-standard.com/markets/ipo/boat-parent-files-updated-drhp-with-sebi-cuts-issue-size-to-1500-crore-125102900766_1.html) · [Caller.Digital](https://caller.digital/blog/bpo-to-voice-ai-migration-playbook-india-2026) · [MyOperator](https://myoperator.com/blog/ai-support-agent-vs-call-center-india-cost-2026) · Bolna agent page and execution logs (23 Dec 2026).
- **At 10,000 calls a day:** use the client's own LLM and TTS keys for volume pricing, keep data in an India region, add fallback providers, and set up automated regression tests for every prompt change.
