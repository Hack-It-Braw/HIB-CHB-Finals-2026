
The challenge processes `.wav` audio files using a speech recognition engine configured with the Javanese locale (`jv-ID`). Standard English or Indonesian text-to-speech generators will fail phoneme recognition. Additionally, Mbok Yu Sum enforces strict traditional etiquette, dietary restrictions, and tracks ordering state across multiple turns via HTTP session cookies.

1. Javanese Honorifics: Every audio request must include polite Javanese honorific tokens (e.g., `mbak`, `yu`, `nyuwun`, `kulonuwun`, `bu`).
2. Stateful Multi-turn Ordering: You must order both a healthy food item (e.g., `sega pecel`, `sayur bening`) AND a healthy drink item (e.g., `es teh tawar`, `wedang jahe`).
3. Session Persistence: HTTP cookies (`session_id`) must be preserved across requests.
4. Avoid Reset Triggers Ordering unhealthy items (`gorengan`, `es teh manis`), using coarse language (`cok`, `jancok`), or omitting honorifics will trigger an immediate Auto-Reset (Game Over), wiping the session state.

## Steps
1. Create a persistent HTTP session to maintain cookie state across requests.
2. Synthesize a Javanese `.wav` audio file ordering a healthy food item with an honorific (e.g., *"mbak nyuwun sega pecel"*). Post it to `/api/order`.
3. Synthesize a second `.wav` audio file ordering a healthy drink item with an honorific (e.g., *"mbak nyuwun es teh tawar"*). Post it using the same session.
4. Extract the flag from Mbok Yu Sum's response message in the final JSON output.