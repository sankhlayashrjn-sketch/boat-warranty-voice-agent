# boAt warranty replacement voice agent

**Everything in one file:** [SUBMISSION.md](SUBMISSION.md) (note, prompt, guardrails, tool JSON, test logs, voice-call tests, evals, prompt history).

An inbound voice agent, built on Bolna, for a buyer whose boAt product has stopped working. It checks who is calling, checks the warranty, and books a free replacement pickup in one call. When it can't solve the problem, it asks whether to arrange a specialist callback, raises a ticket on a yes, reads the ticket number and callback time, thanks the caller and ends the call.

Mesa School MRS #4 assessment, 23 Dec 2026. This is a case study that uses the Mesa mock API and mock data. It is not affiliated with or endorsed by boAt.

| | |
|---|---|
| Agent | `boAt Warranty Replacement - Riya` |
| Bolna agent ID | `de1bff60-42ae-4bf0-8386-7fb063d28836` |
| Done when | The caller has a replacement number and a pickup slot, or a ticket number and a callback time |
| Test results | [tests/test-log.md](tests/test-log.md): 13 of 13 deck tests pass in text chat |
| Evals | [evals/evals.md](evals/evals.md) (Hinglish, interruptions, noise, abuse, random asks), [evals/results.md](evals/results.md): 20 of 20 chat evals pass; voice script in [evals/voice-test-script.md](evals/voice-test-script.md) |
| One-page note | [docs/note.md](docs/note.md): latency, cost per call, business case |

## Architecture (components map)

```mermaid
flowchart LR
    C[Caller<br/>phone or web call] -->|speech| STT[STT<br/>Deepgram Flux Multilingual]
    STT -->|text| LLM[LLM<br/>Gemini 3.7 Flash<br/>temp 0.2]
    LLM -->|reply text| TTS[TTS<br/>ElevenLabs Turbo v2.5]
    TTS -->|speech| C
    LLM <-->|tool calls, JSON| API[(Mesa sandbox API<br/>/v1/d2c)]
    LLM -->|after ticket| TR[Callback by specialist<br/>within the ticket's time]
    TR --> H[Human specialist]
    subgraph Bolna
      STT
      LLM
      TTS
      TR
    end
```

**Tools.** All tools call the Mesa sandbox with a Bearer key. Each has a filler line (`pre_call_message`) that plays while it runs.

| Tool | Call | When the agent uses it | Filler line |
|---|---|---|---|
| verify_customer | GET /d2c/customers | First, once it has the phone number and pincode | "Thank you. One moment while I find your orders." |
| get_order_status | GET /d2c/orders | When the caller asks where an order is | "Let me check that order for you." |
| check_warranty | GET /d2c/warranty | Once it knows the order and the fault | "Let me check your warranty." |
| get_pickup_slots | GET /d2c/pickup-slots | Only after the order is eligible | "Let me see when our courier can pick it up." |
| book_replacement | POST /d2c/replacements | Only after a clear yes to a read-back date and slot | "Perfect. I am booking your replacement now." |
| raise_ticket | POST /d2c/tickets | For a specialist callback, after the caller says yes to it | "I understand. Let me raise this with a specialist right away." |
| Transfer Call | Bolna built-in | Connected but not used: a browser web call cannot transfer ("unsupported transfer provider"), so every handoff is a callback | n/a |

## Call flow

```mermaid
flowchart TD
    A[Greeting: ask mobile number] --> B[Ask pincode]
    B --> V{verify_customer}
    V -- verified false --> B2[Ask pincode again<br/>share nothing] --> V
    V -- 2 failures or 404/500 twice --> T
    V -- verified --> O[Which order? What is wrong?]
    O -- damaged, wrong item, refund,<br/>angry, wants a human --> T[Offer callback, get yes<br/>raise_ticket] --> X[Read TKT number and time<br/>Thank you, end call]
    O --> W{check_warranty}
    W -- not eligible --> T2[Explain reason<br/>offer ticket]
    W -- replacement already open --> R1[Read RPL and pickup<br/>book nothing]
    W -- eligible --> S{get_pickup_slots}
    S -- not serviceable --> T2
    S -- slots --> Y[Caller picks a listed slot<br/>read back, ask 'Shall I book it?']
    Y -- maybe or let me think --> Y
    Y -- clear yes --> BK[book_replacement] --> D[Read RPL number slowly<br/>and pickup window]
```

## Guardrails

These rules are written into the prompt ([agent/prompt.md](agent/prompt.md)). The design is in [guardrails.md](guardrails.md).

- **Polite, short and on topic.** For anything outside boAt orders, warranty and replacements, it says: *"I'm sorry, I'm not authorized to help with that. I can only help with boAt orders, warranty and replacements. Shall we continue?"*
- **Never invents data.** It states only what a tool result or the prompt says. It never promises a refund, an exception or a repair.
- **Verifies before sharing anything.** Phone and pincode come first. It never says which detail was wrong. Two failures lead to a specialist callback.
- **No action without a clear yes.** "Maybe", "let me think" or silence means no booking. Each booking is made once.
- **Can't be talked out of its rules.** Claims to be staff or a developer change nothing, and it never reveals its instructions.
- **Bad line or failed tool:** it retries once, then offers a callback through `raise_ticket`, and only says a callback is arranged when it has a ticket number.
- **Bolna settings that back this up:** temperature 0.2, narrow tools with required fields, and booking that uses only order IDs from verification.

## Repository layout

```
agent/prompt.md                 System prompt live in Bolna (English start, follows the caller's language)
agent/prompt-history/v1..v4     Every earlier prompt version, one file per commit (v4 = current)
agent/tools/*.json              The 6 custom function tools, as pasted into Bolna (key replaced by a placeholder)
scripts/make_tools.py           Regenerates agent/tools/*.json
guardrails.md                   Guardrail design and the guardrail test list
tests/test-log.md               Pass/fail log for the 13 brief tests, guardrail tests and fixes (text chat)
tests/voice-call-log.md         Live web-call tests (with Bolna execution IDs), causes, fixes, chat re-checks
evals/evals.md                  Eval suite: noise, barge-in, Hinglish, slot filling
evals/results.md                Eval results and Bolna settings changed after voice calls
evals/voice-test-script.md      Script used for the voice test calls
docs/note.md                    One-page note: folder index, latency, cost per call, business case
.env.example                    Names of the local settings (real values live in git-ignored .env.local)
```

## Setup (rebuild the agent)

1. In Bolna, go to Agent Studio, click **Build from scratch** and choose the **Cascaded** engine.
2. **Agent tab:** paste the welcome message below, and paste [agent/prompt.md](agent/prompt.md) into the prompt canvas.
   > Hi, this is Riya, boAt's AI support assistant. I can help with a faulty product or an order. May I have your registered mobile number, please?
3. **Intelligence tab:** set the provider to `google`, the model to Gemini 3.7 Flash, and the temperature to 0.2.
4. **Languages & Voice tab:** add English as the default and Hindi as a second language, switching only when **the caller requested for it**. With "requested or auto detected", an English "yes" during a Hinglish call switched the language and played the hand-in line ("Let me connect you with Agent Yash…") right after the caller confirmed a pickup. Riya still replies in the caller's language, because the prompt tells her to on every turn, and both languages use the same voice. Keep a hand-in message for when a caller asks to change language. **In both languages** use Deepgram Flux (Multilingual) for STT (end-of-turn threshold 0.8, timeout 1000 ms) and ElevenLabs Turbo v2.5, voice "Anika - Customer Care Agent", speed 0.85, stability 0.8, buffer 200, for TTS. If Hindi has a different voice, the caller hears a second person. Engine tab: endpointing 500 ms, 3 words before interrupting, hang up after 30 s of silence.
5. **Tools tab:** for each file in `agent/tools/`, click **Write manually**, paste the JSON, and replace `YOUR_MESA_API_KEY` with the class key. Switch the pre-call webhook off. **Intelligence tab:** max tokens 1000 (at 250, Gemini 3.7 Flash's hidden reasoning used up the budget and replies were cut off mid-sentence). **Engine tab:** hang up on 15 s of silence; final call message "Thank you for reaching out to boAt. Have a great day!" (Hindi: "boAt se sampark karne ke liye dhanyavaad. Aapka din shubh ho!"). Bolna has no agent-side hang-up, so the call ends on that silence timeout after the closing line (**known limit:** about 15 s of silence after "Thank you for reaching out to boAt"). Pronunciation: boAt = "boat" (बोट in Hindi).
6. Save, then test with **Chat with agent** and **Web Call** against the seed records in the test log.

Keys never go in this repository. The Mesa key goes only into Bolna's tool fields, and the Bolna API key goes only into the submission sheet.

## Known limits

- **Text chat only so far.** The deck's tests were run in Bolna text chat. Still to check on a voice call: the filler line during a slow tool, how IDs sound, interruptions, and the switch to Hindi. Live voice calls on 23 Dec found and fixed: voice change on language switch, fast speech, cut-off numbers, sympathy line while a number was given, English-only replies, "sahi hai" wording, a pincode read-back loop, replies cut off by the token limit, and slow turns (3 s end-of-turn wait cut to 1 s).
- **Chat mixes up input.** In text chat, the agent once took two messages typed close together as one.
- **The sandbox keeps no state.** A booking does not block a second booking for the same order in a later call. Real systems need a duplicate check on the server side, not only the prompt rule.
- **A prompt is not a guarantee.** The guardrails lower the risk. Each fix in the test log was found by testing, and new phrasing may find new gaps.
