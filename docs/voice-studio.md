# Malayalam Voice Studio

Type Malayalam, hear it spoken: tones, characters, sound effects, and your own (consented) cloned voice.
Malayalam only (`ml`). Personal, non-commercial use (model licence, below).

## Using it

1. **Malayalam Voice** in the sidebar.
2. Type or paste Malayalam (up to 20,000 characters), or **Load example story**.
3. Pick the **narrator voice** and a default **tone**. Characters written as `Name: "…"` are listed automatically,
   each with its own voice. The default voice fits the name: സ്ത്രീ, മിസിസ്, സിസ്റ്റർ, അമ്മ, ചേച്ചി, … get a female
   voice; അച്ഛൻ, മിസ്റ്റർ, …േട്ടൻ, … a male voice; മുത്തശ്ശി / മുത്തച്ഛൻ an elderly voice; കുട്ടി, മോൻ, മോൾ the child
   voice. Each character gets a different voice where possible. Change any of them in its list.
4. **Check before you speak the whole story** (a long story takes minutes):
   - **▶ Listen** under *Tone* plays the first narrator sentence in the chosen voice, tone, intensity, speed, pitch
     and volume.
   - **Live** (on by default) plays it again whenever you change the voice, tone or a slider (on release).
   - The **▶** next to each character plays that character's first line, with its tag (`[nervously]`, …), in the
     voice chosen for them. Changing a character's voice plays it live.
   - Previews use *Fast* quality and are cached: hearing the same thing again is instant. They are kept apart from
     your results (`Music\Mixlumo\.previews`, the last 40 only).
5. **Speak.** Each line can be played on its own and **regenerated** (a new take) without redoing the rest.
6. Download the story (WAV, MP3, FLAC, OGG, M4A). It is saved under `Music\Mixlumo\Malayalam voice - voice <date>`.
   Use the Cutter, Joiner, Pitch & Tempo (lo-fi, echo) and Converter on it like any other audio.

### Script tags

| Tag | Effect |
|---|---|
| `[happy]` `[angry]`/`[angrily]` `[sad]` `[crying]` `[excited]` `[fearful]` `[calm]` `[romantic]` `[whispers]` `[sarcastic]` `[confident]` `[surprised]` | The line's tone (13 presets) |
| `[dramatically]` `[deadpan]` `[confused]` `[proudly]` `[seriously]` `[nervously]` | Extra story tones |
| `[softly]` `[gently]` `[quietly]` → calm; `[worried]` `[anxiously]` → nervous; `[sternly]` `[gravely]` → serious; `[shouting]` `[yelling]` → angry; `[sobbing]` → crying; `[terrified]` → fearful; `[cheerfully]` → happy; `[lovingly]` → romantic; `[mockingly]` → sarcastic; `[firmly]` → confident; `[amazed]` → surprised | Common story words, mapped to the nearest tone |
| `[laughs]` `[giggles]` `[bursts into laughter]` | A laugh (OmniVoice `[laughter]`, with a short "ഹ ഹ ഹ") |
| `[sighs]` `[gasps]` `[hmm]` | Sounds the voice performs (OmniVoice non-verbal tags) |
| `[pause]` `[short pause]` `[dramatic pause]` | Silence (scaled by the Pauses slider) |
| `[dragon voice]` `[robot voice]` `[echo]` `[radio voice]` | Effects applied after speaking |
| `Name: "…"` | A character line, in that character's voice |
| `"…"` | Another character (the "Other quoted lines" voice) |

Unknown tags are skipped with a warning and never read aloud. Emojis are removed.

### Fluent Malayalam: what the studio does to the text

- **Numbers become Malayalam words**, Indian grouping: `1953` → ആയിരത്തിത്തൊള്ളായിരത്തിയമ്പത്തിമൂന്ന്,
  `6,00,000` → ആറ് ലക്ഷം, `2,50,00,000` → രണ്ട് കോടി അമ്പത് ലക്ഷം, `3.5` → മൂന്ന് പോയിന്റ് അഞ്ച്,
  `25%` → ഇരുപത്തിയഞ്ച് ശതമാനം, `10:45` → പത്ത് നാല്പത്തിയഞ്ച്, `10:00` → പത്ത് മണി. Suffixes join the word:
  `1953-ൽ` → …മൂന്നിൽ, `2000-ലെ` → രണ്ടായിരത്തിലെ, `5-ാം` → അഞ്ചാം, `10:45 ന്` → …നാല്പത്തിയഞ്ചിന്.
  Ten or more digits (phone numbers) are read digit by digit.
- **Punctuation is tidied** so sentences land: `....` → `…`, `!!!` → `!`, spacing after commas, and a full stop at
  the end of a line that has none.
- **Long lines are spoken in parts.** Over 200 characters, a line is split at sentence ends (then at commas) and the
  parts are joined with a short natural pause. The model keeps an even pace on short input but rushes or slurs very
  long input. Each part can be regenerated on its own.

### Tones: what is real and what is approximate

The voice model, OmniVoice, has **no emotion switch**. The studio is honest about this, and each line in the result
says which way it was made:

| Badge | How the tone is made | Quality |
|---|---|---|
| **real tone** | The voice has its **own sample recorded in that tone**. OmniVoice copies the delivery of the sample. | Genuinely spoken in that tone |
| **approximate** | No sample for that tone: the normal voice is spoken at the tone's speed, then shaped (pitch, level; a little growl for angry, tremble for crying/fear, softness for whisper, warmth for romantic) | An approximation |

- **Whisper is real for built-in voices**: OmniVoice's voice design has a native whisper style, and each built-in
  voice gets a whisper sample when first used.
- **For real tones with your own voice**, add one 3–10 s sample per tone under *My voices*, with *Tone of this sample*
  set to, for example, *Angry*.
- *Tone intensity* (0–100) scales the shaping. It does not change a real-tone line, which is spoken as recorded.

### Human-sounding emotion: the Emotion recorder

Shaping can only approximate an emotion. What makes a line sound like a person really feeling it is a **human
performance** in the sample, and OmniVoice copies that delivery (and the speaker's accent and colloquial style) onto
any new text. *My voices → Record emotions* makes this a five-minute job:

1. Learn your voice first (or a consenting speaker's): the normal sample.
2. Choose the voice. Every tone has a ready **everyday Malayalam line** written to carry that emotion, and an
   **acting tip** (for example *Angry*: "എത്ര തവണ പറഞ്ഞു? …", hard consonants, pressed voice).
3. **● Record**, read it in that emotion, **■ Stop**. It is learned at once (the line is the transcript, so there is
   nothing to type) and plays a *different* sentence in that tone so you can judge it. **● Re-record** until you
   like it.
4. From then on every line in that tone, for that voice, is a **real tone**.

Tips: act it fully, more than feels natural (the model copies the energy you give it); same mic and room for all
emotions; for slang, say the line the way you really talk.

### Natural sounds

With *Natural sounds* on (default), a passage that turns sad or crying starts with a sigh, a surprised one with an
"ഓ!" gasp, a scared one with a sharp "ആ!" breath. The voice model performs these itself (OmniVoice non-verbal tags),
once at the start of a passage, never on a line that already has its own sound tag, and only at intensity 40 or more.

### Voices

- **Built-in voices** (Female young/adult/elderly, Male young/adult/elderly, Child) are designed once with OmniVoice
  voice design and then frozen, so a character keeps the same voice in every line. They are synthetic, not real people.
- **Your own voice**: *My voices → Add a voice*. Record in the app (microphone) or upload 3–10 seconds of one person
  speaking Malayalam clearly. Type the **exact** words spoken (only those: no story, no `[tags]`, no `Name:`), confirm
  consent, then *Learn this voice*. Clones are approximate: a clean, close recording with an exact transcript works
  best.
- **Checking a voice**: right after learning, the new voice plays a sample sentence. Every voice in *My voices* has
  **▶ Listen**, and each tone chip (▶ Neutral, ▶ Angry, …) plays that tone. **Test a voice with your own text** speaks
  anything you type (up to 400 characters) in any voice and tone.
- **Saved for future use**: learned voices are stored on this PC (`%USERPROFILE%\.audiostudio\voices`), appear in
  every voice list, and stay after restarts and updates. A voice's only sample can't be removed (the voice could no
  longer speak); delete the voice instead.
- **Slang and speaking style**: a cloned voice copies how the sample is spoken. For colloquial Malayalam, record the
  sample in the style you want (and add tone samples in that style); lines in that voice follow it.

## Hardware and speed (measured)

| | GeForce GTX 1650 (4 GB), this PC |
|---|---|
| GPU memory | about 2.0–2.1 GB (model 1.9 GB) |
| Speed, Fast (16 steps) | about **2.1× the speech length** (6.5 s for 3.1 s of speech); whole example story: 42 s of audio in 101 s |
| Speed, Best (32 steps) | about 4.2× the speech length |
| First use | about 20 s model load; each built-in voice takes about 40 s to prepare, once |
| Making a voice profile | about 1.6 s (on the CPU) |

Notes:
- The GTX 1650 has no tensor cores and runs half-precision matrix maths about 5× slower than full precision. The voice
  worker measures this at start-up and keeps fp16 weights but computes in fp32 (4.6× faster, same memory).
- A 4 GB card holds one AI model at a time. Starting a voice job releases the vocal remover's model, and the other way
  round, automatically.
- Without an NVIDIA GPU it runs on the CPU, much slower.

## Setup

```powershell
.\scripts\setup-voice.ps1
```

- This creates a **separate** Python environment (`%USERPROFILE%\.audiostudio\tts-venv`) with PyTorch 2.7.1 + CUDA 11.8
  and OmniVoice (pinned commit `4d5ed0f`), then downloads the model (3.1 GB).
- Mixlumo's own environment is untouched: the two never share packages.
- Needs Python 3.12, git, about 8 GB free disk and an internet connection, once.
- The installed Mixlumo app finds the voice environment automatically. Without it, the page says the engine is not
  installed.

## Architecture

```
static/index.html (Malayalam Voice page)
  │  /api/jobs {tool: "voice" | "voice_profile"}, /api/voice/*
server.py ── same job queue as every tool (one job at a time); GPU hand-over between the voice and separation workers
  │
voice_studio.py ── request validation (Malayalam only), story_script.py parsing, voices, tones (voice_tones.py),
  │                 effects and joining with the existing audio engine (engine.py), regenerate, profile jobs
voice_profiles.py ── profiles, reference-audio and transcript validation, consent records, deletion
voice_engine.py ── starts voice_worker.py with the voice environment's Python; JSON lines over stdin/stdout
voice_worker.py ── OmniVoice, loaded once; exits when idle (5 min) or when Mixlumo exits
```

### API

| Endpoint | Purpose |
|---|---|
| `POST /api/jobs {"tool": "voice", "params": {...}}` | Speak a script. Params: `script`, `voice`, `cast` {name: voice}, `tone`, `intensity`, `speed`, `pitch`, `volume`, `pause`, `quality` (fast/best), `format`, `seed` |
| `POST /api/jobs {"tool": "voice", "params": {"regenerate": <job id>, "lines": [i]}}` | New take of a line of a finished result |
| `POST /api/jobs {"tool": "voice_profile", "params": {...}}` | Learn a voice or a tone sample. Params: `upload`, `transcript`, `tone`, and `name` + `consent: true` (new voice) or `profile` (existing voice). Rate limited: 20 per 10 minutes. |
| `GET /api/jobs/{id}`, `POST /api/jobs/{id}/cancel` | Progress; stop (voice jobs stop after the current line) |
| `GET /api/voice/status` | Engine installed, tones, licence notices, consent text |
| `GET /api/voice/profiles`, `GET/PATCH/DELETE /api/voice/profiles/{id}`, `DELETE /api/voice/profiles/{id}/tones/{tone}` | Voice profiles |

## Licences

| Part | Licence |
|---|---|
| OmniVoice code (k2-fsa) | Apache-2.0 |
| **OmniVoice model weights** | **CC-BY-NC 4.0: non-commercial** (training data). Fine for personal use; not for a paid product. |
| Audio tokenizer (Boson AI Higgs Audio 2) | Boson Higgs Audio 2 Community License (Llama 3 based). Attribution shown in the app; over 100,000 annual users needs a licence from Boson AI. |

The required attribution is shown on the Voice Studio page. Every result carries the line "AI-generated speech
(Mixlumo Voice Studio)."

## Troubleshooting

| Message | Fix |
|---|---|
| "Voice engine not installed" | Run `scripts\setup-voice.ps1` |
| "The GPU ran out of memory" | Close games or browser tabs playing video. Split very long lines. |
| "Line N could not be spoken and was left silent" | *Regenerate* that line, or reword it (bare tags with no words give the model nothing to say) |
| Very slow | First use loads the model (~20 s) and creates built-in voices (once). Use *Fast* quality. |
| Logs | `%USERPROFILE%\.audiostudio\logs\voice-worker.log` |

## Limitations

- Emotions other than whisper are approximate unless the voice has a sample in that tone.
- Clones approximate the reference voice. Similarity depends on recording quality and the exact transcript.
- Numbers: whole numbers up to 99,99,99,999, decimals, percentages and times. Dates like `28/09/1953` are read as
  separate numbers; write them as you want them spoken.
- One generation at a time (previews wait for a running story). On a 4 GB GPU, speech takes about 2–3× its length;
  the first preview after starting also loads the model (about 30 s).
- Pronunciation and slang come from the model's training. A cloned voice copies the sample's style, but words the
  model never learned can still sound bookish. Fine-tuning (LoRA, supported by OmniVoice) is not part of this release.
