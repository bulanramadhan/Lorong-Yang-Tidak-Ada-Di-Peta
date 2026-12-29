# Scene / Shot Generation Template — Semi-3D Horror

> Fill factual fields from the approved screenplay and shot breakdown before generating. Attach the canonical character sheet(s) for every visible character. Never ask the image model to invent missing story facts.

## Production metadata
- Project: Lorong Yang Tidak Ada Di Peta
- Episode ID: [PROLOGUE / E01–E12]
- Scene ID: [E##_SC###]
- Shot ID: [E##_SC###_SH###]
- Screenplay anchor: [exact heading/action/dialogue anchor]
- Prompt version: [version]
- Status: planned / prompt_ready / generated / review / approved / rejected

## Story facts
- Story beat (one visual change): [what changes]
- Location and location state: [canonical location]
- Story time / weather: [exact known time; otherwise unknown]
- Characters visible: [canonical IDs]
- Characters audible but off-screen: [canonical IDs]
- Props and state: [including hand/side/ownership]
- Continuity from previous shot: [position, gaze, movement, costume, wetness, damage, props]
- Continuity into next shot: [required exit pose/action/state]

## Cinematography
- Shot size: [establishing / wide / medium / close-up / extreme close-up / insert]
- Camera angle and height: [description]
- Lens intent: [natural perspective / compressed / intimate close-up]
- Camera movement: [locked / pan / tilt / dolly / handheld; direction and motivation]
- Composition and screen direction: [foreground / midground / background; eyelines]
- Focus: [subject and depth-of-field intent]
- Lighting: [motivated practical source, direction, contrast]
- Color: restrained cool/desaturated horror palette; preserve costume colors and face readability.
- Aspect ratio: 16:9 unless delivery spec says otherwise.

## Character performance
- Character: [ID]
- Emotion: [grounded emotion, not generic label only]
- Observable action: [specific physical action]
- Canonical micro-habit: [only if relevant to this beat]
- Facial expression: [specific, restrained]
- Dialogue: [exact screenplay dialogue or NONE; do not paraphrase]
- Do not add gestures or actions not supported by the script.

## Main generation prompt
Create one cinematic storyboard frame in stylized semi-realistic 3D animated-film rendering. Follow the attached canonical character reference(s) exactly for face identity, hair/hijab, body proportions, costume, graphics, accessories, and silhouette. Preserve the screenplay facts and blocking above. Use physically believable cloth, hair, skin, and environment materials; grounded youthful anatomy; restrained facial stylization; motivated cinematic horror lighting; readable faces and costume details; deliberate film composition; atmospheric tension without visual clutter. Depict only the specified instant, not multiple moments or a montage.

[Insert precise shot-specific scene, staging, camera, lighting, and action description here.]

## Negative prompt
No character redesign, no face drift, no swapped clothing, no missing signature accessories, no altered hoodie graphics, no missing glasses, no hijab change, no adultification, no body-type drift, no invented characters, no extra limbs/fingers, no malformed hands, no contradictory props, no unexplained costume/weather/location changes, no additional dialogue or lettering, no random symbols/logos, no collage, no split-screen, no multi-panel layout, no watermark, no flat 2D anime, no photoreal live action, no chibi, no plastic toy finish.

## Post-generation review
- Story gate: PASS / FAIL — [notes]
- Identity gate: PASS / FAIL — [notes]
- Continuity gate: PASS / FAIL — [notes]
- Cinematic/technical gate: PASS / FAIL — [notes]
- Candidate asset path and checksum: [record after saving]
- Reviewer decision: APPROVED / REJECTED / NEEDS REVISION
- Reviewer notes: [specific changes; do not silently alter canon]
