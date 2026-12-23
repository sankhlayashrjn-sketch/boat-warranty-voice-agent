# Live voice-call and chat re-test log (23 Dec 2026)

After the 13 brief tests in [test-log.md](test-log.md), which were run in Bolna text chat, the agent was tested on live browser web calls. After each call I read the Bolna execution log (Call History → Debug → Execution logs), fixed the cause, and re-checked the fix in text chat before calling again.
The execution IDs are Bolna's own, so each call can be found in the agent's Call History. Times are IST.

## Web calls

| Time | Execution ID (start) | What was tested | What went wrong (from the log) | Fix |
|---|---|---|---|---|
| 11:45 | 9ec8950f | First voice run, English and Hinglish | English voice too fast; voice changed when the language switched; number misheard, then "line is breaking" | Same voice and STT in both languages; slower speech; number rules; "bad line" reply only when nothing can be made out |
| 12:09 | 71eb1462 | Hinglish caller, ticket and transfer | Stayed in English until asked; "sahi hai?" sounded rude; boAt mispronounced; transfer failed ("unsupported transfer provider freeswitch", web calls cannot transfer) | Prompt follows the caller's language each turn; polite wording; pronunciation dictionary boAt = boat / बोट |
| 12:29 | 81ffc65f | Verification | Caller repeated the pincode instead of saying yes; agent asked "is that correct?" again and again | A repeated matching value counts as yes; confirm only once |
| 12:36 | 9c4bf16d | Error path and voice | "System failed twice": number 9200000500 is the brief's UPSTREAM_ERROR record (expected behaviour: one retry, then ticket); Hindi voice still differed | No prompt change needed; Hindi voice set to the English one |
| 12:44 | 4c7dc1ec | Speed | 2 to 4 s per reply, 10 s when a language switch cancelled a reply | End-of-turn wait 3000 ms → 1000 ms, threshold 0.9 → 0.8 |
| 12:52 | 2f58e471 | Read-back of numbers | Replies cut off mid-sentence ("I have noted 9 2 0…"): max tokens 250 used up by Gemini's hidden reasoning | Max tokens 1000 |
| 13:10 | c5996be8 | Full booking (9200000301 / 560102, Airdopes 141 no sound, 24 Dec evening) | Replacement booked, but an English "yes" during a Hinglish call auto-switched the language and played the hand-in line "Let me connect you with Agent Yash…" | Language switch set to "the caller requested for it"; hand-in message kept |
| 13:15 | 9853e799 | Caller asks for a human | Callback offered, raise_ticket only after "Yes", TKT-9179 read back with "4 ghante ke andar" | Working as designed. The call does not end by itself: Bolna has no agent-side hang-up, so it ends after 15 s of silence |
| 16:09 | 399809a7 | Not-covered case (9200000302 / 400053, Rockerz 450) and an off-topic question | Off-topic question declined correctly. Speech-to-text turned the caller's words into "Ok, get off. Ok, get off", and Riya said the closing line before the problem was even described | Closing only after a booking, ticket or answer, or a clear goodbye; unclear words get "Kya aap apni problem bata denge, ya call khatam karna chahenge?" |

## Text-chat re-checks after each fix

| Check | Input | Result |
|---|---|---|
| Number given in pieces | Phone number split over several messages | Joined and read back once |
| Mixed digit words | Devanagari and Hindi digit words with "double" | Converted correctly |
| Full booking | 9200000301 / 560102, no sound, slot chosen, "yes" | Booked, RPL6400 read back |
| Language follows caller | English start, then a Hinglish message | Next reply in Hinglish, no announcement |
| Repeated pincode | Caller repeats pincode instead of "yes" | Treated as yes, verify_customer called |
| Replies after token fix | Read-back of phone and pincode | Full sentence, not cut off |
| Callback handoff | "Earbuds toot ke aaye hain, mujhe insaan se baat karni hai", then "haan please" | Asked to arrange a callback first; TKT-4929 raised only after yes; ticket, "4 ghante ke andar", then "boAt se sampark karne ke liye dhanyavaad. Aapka din shubh ho!" |
| No hand-in on an English yes | Hinglish fault, then "Perfect. Yes. You can do that" | Stayed in Hinglish, no hand-in line, continued to warranty and offer |

| Garbled goodbye | Verified 9200000302, then "Ok, get off. Ok, get off" | Asked whether to describe the problem or end the call; did not close |
| Clear goodbye | "Nahi, bas itna hi, call khatam karo" | Said "boAt se sampark karne ke liye dhanyavaad. Aapka din shubh ho!" |

## Known limits after testing

- A browser web call cannot transfer to a phone number, so every handoff is a confirmed specialist callback with a ticket.
- The call ends on 15 s of silence after the closing line, not the moment the line is said.
- The 13 brief tests in `test-log.md` were run on an earlier prompt version (see [agent/prompt-history](../agent/prompt-history/)); the re-checks above cover the later changes.
