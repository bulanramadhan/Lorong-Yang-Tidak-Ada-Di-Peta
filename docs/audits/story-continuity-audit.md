# Story & Character Continuity Audit

**Source reviewed:** `stories/story.md` at commit `612bb3a50925cc7c80739746913e95b7ca4fd9b2`  
**Audit type:** Textual continuity and canon audit  
**Status:** Findings recorded; source screenplay not rewritten in this pass.

## Summary
The story has a clear central device (voice imitation + micro-habits), a coherent emotional center (Kira/Ratri), and a repeatable visual/audio identity (02.17, radio static, jasmine, wet earth). The main risks are rule logic, timeline transitions, prop continuity, and interactive choices that currently do not branch the plot.

## Findings

| ID | Severity | Location | Finding | Recommended correction |
|---|---|---|---|---|
| ST-01 | High | Ep. 1, Rule 1 | “Jangan pulang setelah magrib” is ambiguous: the group arrives at the family house at 18.05, after the rule is displayed. It reads as if they already violated it. | Define the rule precisely (e.g. do not leave/return to the village after magrib) and use that exact meaning in every occurrence. |
| ST-02 | High | Ep. 2 | Xandria asks “siapa yang di kamar mandi?” and the mirror says “SATU SUDAH MENJAWAB.” Clarify that any verbal response to the knock—not only a direct answer—lets the house record a voice. Seed this interpretation in Rule 3. |
| ST-03 | High | Ep. 2 / Rule 4 | “Ratri” is spoken three times by the entity, while Rule 4 says not to let *it hear the name* three times. Clarify whether the rule counts anyone speaking the name or the entity repeating it. Avoid accidentally making the rule self-triggering without consequence. |
| ST-04 | Medium | Ep. 4 | Rule 7 says stop saying names when birds stop singing, but the scene uses several names around the well. Establish whether birds have stopped at that moment; if so, remove names or show the consequence. |
| ST-05 | High | Ep. 8–12 | Kira places the Ratri photo on the floor in Ep. 8, but later holds it in Ep. 9–12 without a recovery beat. Add a clear retrieval moment or make the photo stay with Kira. |
| ST-06 | High | Ep. 10–11 | Ep. 10 appears to deliver a complete escape, then Ep. 11 resumes danger. The bridge is too thin. Add a clear time jump and show that the voice recording—not the village itself—followed Xandria home. |
| ST-07 | Medium | Ep. 11–12 | Rule 14 appears late and the audience has no prior evidence that calling the voice owner's real name breaks the recording. Foreshadow the mechanism (e.g. a line in the notebook/radio log) or label Rule 14 as a hidden/final rule discovered in the recording. |
| ST-08 | Medium | Ep. 10 and Ep. 12 | Knock count and sound design need a single convention. Sequences written as one knock + two knocks + one knock can be heard as four knocks, while dialogue calls it the third. Specify pauses and which knock is the “third.” |
| ST-09 | Medium | All episodes | A/B comments are framed as decisions but the next episode does not acknowledge or branch on the selected option. This may disappoint viewers. | Either create actual alternate branches or label them as audience engagement prompts and keep canon progression independent. |
| ST-10 | Medium | Ep. 1 onward | Narration alternates between second-person “kamu” and third-person character blocking. | Define narrator convention: second-person audience framing for hooks/bridges, third-person limited scene action; avoid switching inside a paragraph. |
| ST-11 | Low | Ep. 7 | “Malam ketiga” timeline is not anchored to the preceding episodes; Episode 4 calls a false morning and Episode 6 returns to the house. | Add day/night labels or a simple elapsed-time marker to each episode. |
| ST-12 | Medium | Ep. 12 | Rule 14 says call the real owner of the voice, but the script only shows the friends saying “Xandria.” Explain that the name is spoken by the three authentic friends together, and that Xandria must affirm his identity. |

## Character continuity checks
- **Clara:** finger tapping is established in Ep. 1 and appears at the end; keep it as a stress/decision tell. Her emotional vulnerability to family voices is introduced in Ep. 7; echo it briefly in the finale.
- **Xandria:** nervous voice break and humor-as-defense are consistent in Eps. 1–3 and 11–12. His warehouse trauma is introduced in Ep. 7 and should be foreshadowed before E7 if it becomes the final mechanism.
- **Nana:** three-count breathing is established in Eps. 1 and 11. Ensure every deliberate use is three beats, and keep her observation role active rather than only reacting.
- **Kira:** photo-touching is central, but the photo's physical movement is inconsistent after E8. Her guilt confession should remain stable: she left Ratri during evacuation and later opened the forbidden door.
- **Ratri:** maintain ambiguity between the real missing child and the entity impersonating her.

## Proposed editorial decisions (recommended, not silently applied)
1. Clarify Rule 1 as a travel/exit restriction rather than a ban on entering the family home after sunset.
2. Make Rule 3 explicitly cover any verbal response to a knock, including questions.
3. Make Rule 4 count the entity hearing the name from a human source; its own repetition does not count.
4. Keep the Ratri photo with Kira in E8, or add a retrieval beat at the start of E9.
5. Add an Ep. 10 final line that the village has released them but the radio/voice imprint remains with Xandria; bridge into Ep. 11 with a clear “several weeks later.”
6. Foreshadow Rule 14 with a partial recording or note in E9/E10.
7. Treat A/B prompts as engagement-only until a real branching production format is implemented.
8. Standardize knock choreography in the screenplay and sound design sheet.

## Media review limitation
The repository contains Git LFS pointers for media. The audit can verify pointer metadata (OID and declared byte size), filenames, and mapping gaps. It cannot certify the visual content, video playback, resolution, frame rate, audio, or whether the remote LFS objects are retrievable from the current connector session. Those checks remain pending a real media download/playback review.
