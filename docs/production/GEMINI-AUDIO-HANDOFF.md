# Gemini Audio Handoff — Send This Package to Gemini

This is the handoff entry point for generating the audio of **Lorong Yang Tidak Ada Di Peta**.

## Files to provide to Gemini

Attach these files together when possible:

1. `prompts/audio/gemini-audio-generation-brief.md` — master generation instructions.
2. `stories/story.md` — canonical screenplay and exact dialogue source.
3. `docs/story-bible.md` — character identity, voice behavior, and story continuity.
4. `docs/production/audio-production-plan.md` — voice direction, technical delivery, sound palette, and review requirements.
5. `docs/production/episode-audio-cue-sheet.md` — episode-by-episode cue planning.

If Gemini only accepts one file, send this handoff document and the master prompt first, then provide the relevant screenplay excerpt for each batch.

## Recommended first request

Do not generate all episodes immediately. Start with **voice reference tests** for the eight voice IDs:
- VO-NARRATOR
- VO-CLARA
- VO-XANDRIA
- VO-NANA
- VO-KIRA
- VO-RATRI
- VO-PAK-WIRYO
- VO-SULASTRI

Ask Gemini to generate one short sample per voice, using only the supplied sample text and the direction in the master prompt. Review and approve the identities before generating the full series.

## Recommended generation batches

1. Voice reference tests (eight separate samples).
2. Prolog.
3. Episodes 1–3.
4. Episodes 4–6.
5. Episodes 7–9.
6. Episodes 10–12.
7. Pickups, corrections, and alternate takes.

Within each episode batch, generate clean dialogue/narration separately from ambience and one-shot SFX. If the generation interface cannot isolate speakers, split the scene into smaller requests. Never allow a tool limitation to silently omit lines.

## Required Gemini delivery report

For each exported file, ask Gemini to report:
- Intended filename and asset ID.
- Episode and scene/section.
- Voice ID or sound cue.
- Take number.
- Actual file format/container and codec if known.
- Actual sample rate, bit depth, and channel count if known.
- Duration.
- Any pronunciation, truncation, or generation limitation.

The preferred interchange is WAV, 48 kHz, 24-bit; however, report the actual export properties. Do not claim that an unavailable format was generated.

## After Gemini generation

Upload the original audio files here without recompressing them if possible. Include the delivery report and completed manifest if Gemini can produce them. I will then:
1. Inspect file integrity and metadata.
2. Check dialogue completeness and character continuity against the screenplay.
3. Identify clipping, silence, unwanted artifacts, and inconsistent voice identity.
4. Organize approved assets and update the audio manifest.
5. Prepare the Colab/FFmpeg assembly and rendering workflow.

**Important:** Gemini-generated files are not automatically approved. Keep every original take; approval and final mix happen after review.
