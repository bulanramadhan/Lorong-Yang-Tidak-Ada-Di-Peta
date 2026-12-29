# Audio Production Plan — Lorong Yang Tidak Ada Di Peta

**Status:** Production specification v1.0 — ready for Gemini audio generation after creative approval.  
**Canon source:** `stories/story.md` and `docs/story-bible.md`.  
**Purpose:** Define a repeatable audio workflow while keeping Gemini as a replaceable generation tool and Colab/FFmpeg as the downstream assembly environment.

## 1. Production boundary

This project uses three separate deliverables:

1. **Voice assets:** narrator, character dialogue, recorded messages, and entity/mimic performances.
2. **Sound-design assets:** ambience, one-shot sound effects, transitions, and designed radio/telephone textures.
3. **Final episode mix:** assembled later from approved voice and sound-design assets in the editing/render pipeline.

Gemini is used by the project owner to generate audio. This repository stores prompts, direction, asset IDs, manifests, and review decisions; it does not assume direct Gemini API access or automatically generate audio.

## 2. Canonical source and priority

When sources conflict, use this order:

1. Latest approved `stories/story.md`.
2. `docs/story-bible.md`.
3. This direction document and the episode cue sheet.
4. Individual generation prompts.

Do not invent dialogue, change plot facts, resolve Ratri's ambiguity, or add new rules. Spoken screenplay text must remain verbatim unless the owner approves an editorial revision. Production directions in square brackets are not spoken.

## 3. Voice cast and performance bible

The voice descriptions below are direction, not claims about a particular real person. Keep the same voice identity across every episode. Generate short approved reference samples first and reuse the same voice settings/reference workflow for later batches wherever Gemini supports it.

| Voice ID | Character | Direction |
|---|---|---|
| VO-NARRATOR | Narrator | Adult Indonesian storyteller; clear, intimate, controlled, low-to-mid register; restrained suspense, not theatrical shouting. The narrator addresses the audience in second person in hooks/transitions and narrates scene blocking in third person. |
| VO-CLARA | Clara | Young adult woman; firm, concise, sharp diction, dry humor. Under stress, tension rises but she remains decisive. |
| VO-XANDRIA | Xandria | Young adult man; conversational Indonesian with natural use of “gue”; talkative and lightly humorous as a defense. Nervous line endings may crack slightly; when trauma is triggered, humor drops and breath becomes less steady. |
| VO-NANA | Nana | Young adult woman; soft, measured, calm, observant. Deliberate pauses; when preparing to speak, preserve the three-count breathing habit where written. |
| VO-KIRA | Kira | Young adult woman; quiet, thoughtful, restrained. Short careful phrases; emotion should emerge gradually rather than through constant crying. |
| VO-RATRI | Ratri / childlike imitation | Childlike female voice, intimate and unsettling rather than cartoonishly spooky. Keep ambiguity: a voice or appearance resembling Ratri is not proof that it is the real Ratri. |
| VO-PAK-WIRYO | Pak Wiryo | Older adult man; grounded, weary, restrained fear. |
| VO-SULASTRI | Sulastri / recording | Adult or older adult woman; warm but distant, as if heard from an old recording. Avoid exaggerated ghost effects in the raw voice. |

### Entity and imitation rule

An entity that imitates a known character should not be assigned an unrelated new voice identity. Start from the relevant canonical voice asset, then create the altered version during sound design (timing, filtering, distance, pitch treatment, stereo placement, or a slight delay). The one-second-late imitation motif must be designed deliberately and must not make dialogue unintelligible.

## 4. Language, pronunciation, and delivery

- Spoken language: natural Indonesian, following each character's established register.
- Preserve names exactly: Karangweni, Clara, Xandria, Nana, Kira, Ratri, Pak Wiryo, Sulastri.
- Preserve “gue” for Xandria where it appears; do not normalize it to “saya”.
- Do not translate, paraphrase, or embellish dialogue.
- Read times as natural Indonesian speech when spoken; the visual clock motif remains **02.17**.
- Do not read episode labels, timestamps, scene headings, stage directions, markdown, or sound-effect labels aloud.
- Keep consonants clear and avoid overacting. Horror comes from restraint, proximity, silence, and contrast.
- Record each line/short beat separately when the tool allows. If it only supports longer clips, generate one scene at a time and retain clear pauses between speakers.

## 5. Sound-design palette

| Motif | Audio treatment | Continuity |
|---|---|---|
| 02.17 | Subtle low clock pulse or near-silence before/after the time reveal | Recurring identity cue, not a loud musical sting every time |
| Radio | Narrow-band static, unstable tuning, slight speaker distortion | Radio static must be distinct from ordinary rain/noise |
| Jasmine + wet earth | No literal smell sound; use a recurring restrained low ambience/texture when the story signals the motif | Avoid using the cue as generic background in neutral scenes |
| Three knocks | Exactly three separate single knocks, with perceptible pauses: knock 1, pause, knock 2, pause, knock 3 | Never render as a 1+2+1 pattern or four knocks |
| Delayed reflection/imitator | A carefully timed delayed or offset duplicate, sometimes filtered | Preserve intelligibility and the one-second-late canon when explicitly called for |
| Well / corridor | Controlled dark reverb and distance | Do not drown out dialogue |
| Silence | Deliberate drop in ambience/noise floor | Silence is an authored beat, not a missing audio file |

Avoid continuous horror music under every line. Use dynamic range and silence. Music, if generated, must be a separate optional stem and must not obscure speech or signature effects.

## 6. File delivery specification

Preferred interchange:
- Speech and SFX masters: WAV, PCM, 48 kHz, 24-bit if supported.
- Mono for isolated dialogue/voice lines; stereo for ambience and spatial effects.
- If Gemini only exports another format, retain the original and convert a working copy later with FFmpeg.
- No clipping; leave headroom for final mix. Do not normalize every isolated clip independently to an identical loudness.
- Avoid baked-in music, reverb, or radio filters on clean character dialogue unless the prompt explicitly requests a processed in-world recording.

### Naming

Use lowercase ASCII, stable IDs, and no spaces:

`{episode}_{track}_{speaker}_{line-id}_{take}.{ext}`

Examples:
- `pro_voice_narrator_pro-vo-001_take01.wav`
- `e02_dialogue_xandria_e02-dlg-014_take01.wav`
- `e10_sfx_knock_three-e10-sfx-003_take01.wav`
- `e11_ambience_radio-static-e11-amb-002_take01.wav`

Keep the source prompt and generation notes with every delivery batch. Never overwrite an approved take; increment the take number.

## 7. Generation sequence

1. Generate one short voice-reference sample for each of the eight voice IDs.
2. Review and approve the voice identity before generating the full script.
3. Generate dialogue/narration in scene-sized batches, preferably one speaker per clip.
4. Generate SFX and ambience separately from dialogue.
5. Deliver audio plus a completed copy of `production/audio/manifest.template.json`.
6. Review pronunciation, exact wording, emotional continuity, clipping, silence, and unwanted artifacts.
7. Only approved assets enter the episode assembly manifest.
8. Colab/FFmpeg later handles timing, layering, mixing, loudness, subtitles, and final encoding.

## 8. Review checklist

- [ ] Spoken words match the screenplay exactly.
- [ ] No stage direction or filename is spoken.
- [ ] Character voice remains consistent with the approved reference.
- [ ] Indonesian pronunciation and names are correct.
- [ ] Emotional progression matches the scene.
- [ ] No unintended extra words, breaths, music, or sound effects.
- [ ] No clipping, truncation, abrupt cut, or generated speech tail.
- [ ] Three-knock sequences contain exactly three separate knocks.
- [ ] Entity imitations remain recognizable as the intended source voice.
- [ ] File name, asset ID, take number, format, sample rate, and channel count are recorded.

## 9. Explicitly unresolved items

- Final episode loudness target and delivery codec will be chosen after the publication platform/profile is confirmed.
- Exact line-by-line audio asset IDs are assigned during script breakdown; this plan does not fabricate timestamps or dialogue not present in the screenplay.
- Visual media review and the final audiovisual synchronization pass remain pending receipt and inspection of binary assets.
- Gemini feature/model output limits may vary. If one prompt cannot produce a clean isolated clip, split the task into smaller scene/line requests rather than sacrificing dialogue accuracy.
