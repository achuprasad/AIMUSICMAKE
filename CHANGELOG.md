# Changelog

## 1.3.2 — 2026-11-29

### Fixed (Malayalam Voice Studio)
- **"LibsndfileError: Error opening … 000.raw.wav"** after pressing Stop, or after Live preview replaced a preview
  that was still being made. The voice engine's reply to the stopped request stayed queued, and the next request
  took it as its own answer and skipped its line. Every request now carries an id, a stopped request is read to its
  end, and a line that is still missing is left silent with a warning instead of failing the whole story.
- A voice deleted while a story was using it made lines fail with a technical "file not found". Deleting a voice or
  a sample now waits until no speech is being made, and a missing sample gives a clear message.
- **Out of GPU memory** (for example a second Mixlumo window holding the voice model) stops once with a clear reason,
  instead of a long technical error repeated for every line.

## 1.3.1 — 2026-11-28

### Added (Malayalam Voice Studio)
- **Emotion recorder** (*My voices → Record emotions*): every tone has an everyday Malayalam line written for that
  emotion and an acting tip. Record it (about 5 s), it is learned at once and played back on a new sentence; that
  tone is then spoken from your own performance, so it sounds genuinely human, in your accent and style.
- **Natural sounds**: a sigh at the start of a sad passage, a gasp for surprised or scared ones, performed by the
  voice model (switch under *Tone*).
- Up to 40 voice samples per 10 minutes (was 20), so all emotions plus retakes fit in one session.
- **Listen before you speak a whole story**: ▶ Listen plays the first narrator sentence in the chosen voice, tone and
  settings; **Live** replays it whenever the voice, tone or a slider changes; ▶ next to each character plays their
  first line with its tag. Previews are fast, cached (instant the second time) and kept apart from results.
- **Hear and test your voices**: ▶ Listen on every learned voice, ▶ on each tone sample, and *Test a voice with your
  own text*. A newly learned voice plays itself straight away and says it is saved for future use.
- **Characters get a fitting voice**: names like സ്ത്രീ, മിസിസ്, സിസ്റ്റർ, ചേച്ചി get a female voice, അച്ഛൻ, …േട്ടൻ
  a male one, മുത്തശ്ശി/മുത്തച്ഛൻ an elderly one, കുട്ടി the child voice (it was by position only, so a woman
  could get a deep male voice).
- Story tones **Serious** (ഗൗരവം) and **Nervous** (പരിഭ്രമം), and common story tags: `[seriously]`, `[nervously]`,
  `[softly]`, `[gently]`, `[worried]`, `[shouting]`, `[sobbing]`, … (these were ignored with a warning).
- **More fluent Malayalam**: all numbers read as Malayalam words (1953, 6,00,000, 3.5, 25%, 10:45, 1953-ൽ, 5-ാം),
  tidier punctuation, and lines over 200 characters spoken in sentence-sized parts (the model rushes long input).

### Fixed
- A cloned voice could be left with **no samples** (removing its only sample was allowed): it then showed "no
  samples" and could not speak. The last sample can no longer be removed, removing a sample asks first, and a voice
  without samples says what to do.
- A story line pasted as the transcript (with `[tags]` or `Name:`) is refused with a clear message: the transcript
  is only the words spoken in the recording.

## 1.3.0 — 2026-11-28

### Added
- **Web app in Docker**: multi-stage `Dockerfile` (CPU or NVIDIA GPU via `TORCH_INDEX`), `docker-compose.yml`
  and a GPU override. Data lives in a `/data` volume; models download on first use. See `docs/docker.md`.
- `AUDIO_STUDIO_WEB=1` (web mode: no "Open folder" buttons) and `AUDIO_STUDIO_HOST` (listen address,
  still `127.0.0.1` by default; the image sets `0.0.0.0`).
- **Malayalam Voice Studio** (new page): type Malayalam and hear it spoken, on this PC, offline after setup.
  - Engine: OmniVoice (k2-fsa) in its own worker process and Python environment (`scripts/setup-voice.ps1`), so it
    never conflicts with the vocal remover. Model weights are CC-BY-NC: personal, non-commercial use.
  - 13 tone presets plus 4 story tones. A tone is spoken genuinely when the voice has a sample in that tone, otherwise
    shaped (marked "approximate"). Built-in voices have a real whisper.
  - Story scripts: tags for tones, laughs, sighs, pauses and effects (`[dragon voice]` …); characters (`Name: "…"`) get
    their own voices. Each line can be played and regenerated.
  - 7 built-in voices (designed once, then frozen so characters stay consistent), and your own cloned voices:
    record or upload 3-10 s, exact transcript, required consent, a sample per tone, rename and delete.
    Recordings are not kept.
  - Fast on 4 GB GPUs: fp16 weights with fp32 maths on cards without tensor cores (4.6x faster on a GTX 1650), and
    voice profiles encoded on the CPU. Only one AI model uses the GPU at a time (automatic hand-over).
  - Safety: Malayalam-only validation, path and id checks, a rate limit on cloning, cross-site blocking, an AI-speech
    disclosure, licence attribution. 100+ new automated tests, plus `scripts/voice_real_check.py` for the real model.

### Fixed
- Opening Mixlumo while an **older** Mixlumo was still running showed the old one (it reused whatever
  Mixlumo answered on port 7860), so after an update you could still be using the previous version.
  The app now reports its version, and the launcher only reuses a running copy of the same version;
  otherwise it starts its own on the next free port.

## 1.2.1 — 2026-11-24

### Fixed
- **Key changes and keep-key speed changes lost loudness** in the downloaded file, worst on notes that
  follow silence (most songs start with some): up to −23 dB at +12 semitones, −6 dB at 0.6×. The time
  stretch now uses a phase-locked vocoder; notes keep their level within 0.1 dB and their exact pitch.
- **Live preview now matches the downloaded file** (measured with `scripts/compare_preview.py`):
  - Lo-fi tone colour: the preview used gentler filters (and Web Audio reads filter Q in dB); now the
    same Butterworth filters as the file, within 0.1 dB per octave band.
  - Lo-fi level: the preview was about 5 dB louder; it now measures the same level as the file.
  - Lo-fi hiss and crackle: same kind and level of noise as the file; bit-crush after the noise in both.
  - Live key shift was up to 25 cents out of tune (crossfade between out-of-phase taps); it now aligns
    each crossfade to the waveform and matches the file to within 0.5 cents, down to 55 Hz.
- New browser test: the "Lo-fi chill" preset's live preview and download must match in pitch, speed,
  echo timing and level, tone colour, loudness and hiss.

## 1.2.0 — 2026-11-24

### Added
- Pitch & Tempo: **Lo-fi** (warm filtering, tape saturation, bit-crush, soft vinyl hiss and crackle;
  amount 5–100) and **Echo** (delay 50–1000 ms, repeats, echo volume). Both are heard live in the preview
  and rendered into the downloaded file. Presets: "Lo-fi chill", "Slowed + Echo", "Reset".

## 1.1.0 — 2026-11-24

### Changed
- **New name: Mixlumo** (was "Local Audio Studio"). App window title, EXE (`Mixlumo.exe`), installer
  (`Mixlumo-Setup-1.1.0.exe`), Start-menu entry and results folder (`Music\Mixlumo`). The installer keeps
  the same ID, so 1.1.0 installs over 1.0.0. Search-engine and sharing tags added to the page.

### Added
- Themes: Light, Dark and Auto (follows Windows), seven accent colours plus any custom colour; remembered
  per browser; text contrast meets WCAG AA in every theme/accent combination (tested).
- Copyright notice (© 2026 Achu Prasad. All rights reserved.) in the app, source files, EXE properties and
  installer.
- Help & Feedback page: feature requests, suggestions, bug reports, questions, rating, roadmap voting, FAQ, "your submissions"; e-mail to the owners (private addresses, SMTP over TLS, hourly cap); GitHub issue forms and "Send via GitHub" for the offline app.
- App-wide request guards: same-origin check on every write request, 64 KB JSON limit, security headers.

### Fixed
- The AI worker now exits when the app is killed or crashes (orphaned workers used to keep GPU memory).

## 1.0.0 — 2026-11-23 (first release)

### Added
- AI vocal removal and stem separation: BS-RoFormer, Mel-Band RoFormer, Demucs 2/4/6 stems.
- Live progress (%, current step, ETA) driven by the models' own chunk loops.
- Stem mixer: synced playback, mute/solo/volume, waveform seek, export mix.
- Pitch & Tempo with Speed presets, *Keep original pitch* (time-stretch or tape mode), live preview.
- Key & BPM finder with Camelot code; Cutter with fades; Joiner with crossfade; Converter.
- Source preview player on every tool; Remove and Replace for uploaded files.
- AI engine in a separate process: crash isolation and full GPU memory release after 5 idle minutes.
- Windows desktop app: offline .exe (bundled ffmpeg and models), Setup.exe, portable ZIP.
- Quality gate (`run_tests.ps1`), GitHub Actions CI, MUSDB18 objective quality benchmark.

### Fixed (found by testing; each has a regression test)
See progress.md, "Defects found by testing", items 1–16.
