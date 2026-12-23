# Recording Instructions

These instructions are for the speaker who records the scripts in this folder.
Read them once before the session. The session takes about 90 minutes with breaks.

## 1. Permission comes first

Record only your own voice, and only if you agree to all points below.
Fill in and sign the consent statement before the first recording. Keep a copy.

> **Consent statement**
>
> I, ______________________ (name), confirm that:
>
> 1. The recordings are of my own voice, and I make them of my own free will.
> 2. I allow ______________________ (person or team) to use these recordings to train a
>    voice conversion model (RVC) of my voice.
> 3. I allow the trained model to be used for real-time voice conversion with w-okada
>    VCClient and RVC, for this purpose: ______________________________________.
> 4. The recordings and the model may be used by: ______________________ only.
>    They will not be shared, sold, or published without my new written permission.
> 5. The model will not be used to deceive people, to pretend to be me without my
>    knowledge, or for anything unlawful.
> 6. I can withdraw this permission at any time. On withdrawal, the recordings and all
>    models trained on them will be deleted.
>
> Date: ____________  Signature: ______________________

If any point is not acceptable, stop and change the agreement before you record.

## 2. Recording format

| Setting | Value |
|---|---|
| File type | WAV (uncompressed PCM). Do not use MP3, AAC, or OGG. |
| Channels | Mono |
| Sample rate | 48 kHz |
| Bit depth | 16-bit or 24-bit |
| Peak level | Between -12 dB and -6 dB. Never let the meter reach 0 dB (clipping). |
| Processing | None. Turn off noise suppression, echo cancellation, auto gain, EQ, and effects. |

Use the same microphone, the same settings, and the same room for the whole dataset,
including the evaluation script.

## 3. Room

- Choose a small, quiet room with soft surfaces (carpet, curtains, a bed, a full wardrobe).
- Turn off fans, air conditioning, and anything that hums. Close windows and doors.
- Silence your phone and computer notifications.
- Record 10 seconds of silence at the start. It helps with noise checks later.

## 4. Microphone

- Keep the same distance for the whole session: about 15 to 20 cm (one hand width) from your mouth.
- Use a pop filter, or place the microphone slightly to the side of your mouth.
- Do not touch the microphone, the cable, or the desk while you speak.
- Sit or stand the same way in every part. Mark your position if you take a long break.
- Read from a screen or from a paper on a stand. Do not hold paper that can rustle.

## 5. How to speak

- Use your natural voice, your own accent, and your normal speaking pace.
- Do not act, do not over-pronounce, and do not copy another accent.
- Keep your volume steady. Read questions as questions and exclamations with real energy.
- Follow style hints in (round brackets), but do not read the hint aloud. For a "soft" hint,
  speak quietly with voice; do not whisper.
- Do not read prompt IDs in [square brackets].
- Leave about one second of silence before and after each sentence.
- Old or unusual words: say them the way that feels natural to you, and keep going.

## 6. Breaks

- Take a break of one or two minutes at every BREAK line in the script (about every 10 minutes).
- Drink water at room temperature. Avoid recording when you have a cold or a tired voice.
- Stop for the day if your voice gets rough or your throat hurts. Continue another day at the
  same time of day, with the same setup.

## 7. Mistakes and re-recording

Re-record a sentence when you:

- say a wrong word, skip a word, or stumble;
- cough, laugh by accident, or breathe loudly into the microphone;
- hear a noise (door, car, phone, chair, keyboard, paper);
- speak much louder, quieter, or faster than in the other sentences;
- see the level meter clip.

How to do it: stop, wait two seconds in silence, then read the whole sentence again from
the start. Do not repair only one word. Remove the bad take later, or write down its prompt ID.

In the unscripted part, small pauses, "um", and laughter are fine. Do not re-record them.

## 8. Files and folders

- Simplest way: record one WAV file per script part, for example `TR_part1_arctic.wav`.
  RVC cuts long files into short pieces by itself.
- Better way, if you have time: save one file per prompt, named by prompt ID, for example
  `TR-ARC-001.wav`. Then each file matches one row in `dataset_manifest.csv`.
- Put training files in one folder and evaluation files in a different folder.
  Never put evaluation recordings into the RVC training folder.
- Listen to a few seconds from every part before you finish. Make a backup copy.

## 9. Quick checklist

- [ ] Consent statement signed
- [ ] WAV, mono, 48 kHz, 16-bit or 24-bit, no processing
- [ ] Quiet room, notifications off
- [ ] Fixed microphone distance, pop filter in place
- [ ] Test recording made and checked (no clipping, no hum)
- [ ] Water ready, breaks planned
- [ ] Training and evaluation saved in separate folders, backup made
