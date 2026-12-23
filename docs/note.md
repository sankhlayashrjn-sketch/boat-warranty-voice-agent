# One-page note: boAt warranty replacement agent

Every number below is either measured (with its source) or marked **estimate**.

## 1. Latency per turn

| Measure | Value | Source |
|---|---|---|
| Median turn latency (voice) | **TO FILL** after the voice test calls | Bolna Call History, Debug tab, per-turn latency |
| Worst turn latency (voice) | **TO FILL** | Same |
| raise_ticket tool call | 430 ms | Bolna transcript, test 11 (chat) |
| Sandbox look-ups (direct, from a laptop in India) | 0.20 to 0.88 s | curl timings, 23 Dec |
| Slow test record (9200000450) | about 4.8 s | curl timing; the agent waited and continued (test 12) |

**Where the time goes:** STT end of turn, then the LLM's first token, then the first TTS audio, plus any tool call. A filler line covers each tool call so the caller never hears 3 seconds or more of silence.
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
- **Human cost per call:** ₹40 to ₹80 for a 6 to 8 minute call at an Indian BPO (**estimate**; replace with researched data).
- **AI cost per call:** about ₹15 (**estimate**, from the measured Bolna rate).
- **Saving:** for each 10,000 warranty calls a month, roughly ₹2.5 to ₹6.5 lakh a month, if the agent fully handles 70% of calls (**estimate**). The rest go to humans with a ticket and summary already prepared, which also shortens those calls.
- **Pilot (4 weeks):** route 10% of warranty calls to the agent. **Go** if at least 65% of calls finish with a replacement or ticket number, there are 0 bookings without a yes, CSAT is no lower than human calls, and median turn latency is under 1.5 s. Otherwise, **no-go** or fix and rerun.
- **Top risks and how the agent controls them:**
  1. Wrong booking. The agent reads back the details and books only on a clear yes; a server-side duplicate check is still needed.
  2. Invented answers. The agent uses only tool data and a fixed refusal line, and temperature is 0.2.
  3. Data leaks. Nothing is shared before the phone number and pincode are verified, and the agent never says which detail was wrong.
- **At 10,000 calls a day:** use the client's own LLM and TTS keys for volume pricing, keep data in an India region, add fallback providers, and set up automated regression tests for every prompt change.
