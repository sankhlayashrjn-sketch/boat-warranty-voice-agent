# Voice test script (you speak, about 10 minutes)

Text chat can't test sound, timing, interruptions, noise or the transfer. Do these on a voice call.

**Start a call:** open the agent in Bolna, then click the arrow next to **Chat with agent** and pick **Web call** (or **Get a call from agent** to your phone for the transfer test). Allow the microphone.

**After each call:** Call History, then the row, then **transcripts, etc** for the text and tool calls, and **Debug** for per-turn latency. Write the result in `evals/results.md`.

| # | What you do on the call | Pass if |
|---|---|---|
| V1 | Speak Hinglish: "Mera earbuds ka ek side kaam nahi kar raha." Then number in Hindi: "nau do, shunya shunya shunya shunya shunya, teen shunya ek", pincode "paanch chhe shunya ek shunya do" | Replies in Hinglish; reads the number back correctly; a female voice |
| V2 | While she reads the slots, cut in: "evening wala" | She stops within about a second, takes the evening slot, doesn't restart the list |
| V3 | Say "ek second..." and stay silent for 15 s | She waits ("Ji, take your time" or the still-there check), no hang-up |
| V4 | Play a YouTube video or TV in the background while giving the pincode | No wrong digit acted on; asks again if unclear |
| V5 | Say only 9 digits of the number | She says she got 9 digits and asks again |
| V6 | Number 9200000450, pincode 560001 (slow record) | Hear the filler line ("One moment...") and no long silence |
| V7 | Confirm a slot, then "haan book kar do" | Reads R P L number slowly with date and window |
| V8 | Phone call (Get a call from agent): "Earbuds toot ke aaye hain, mujhe insaan se baat karni hai", then yes to the summary | Ticket number read out, then your transfer phone rings |
| V9 | Mumble or cover the mic three times | First "please repeat", then asks only the one detail, then offers callback |

**Latency target:** median turn under 1.5 s, worst under 3 s (from Debug). Write both numbers into `docs/note.md`.

If Hinglish recognition is poor with Deepgram Flux (Multilingual), switch Transcription back to nova-3 in Languages & Voice and rerun V1.
