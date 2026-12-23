# English Voice Dataset Materials for RVC

This folder holds a complete English reading script for recording one speaker's voice.
The recordings are meant to train a custom RVC (Retrieval-based Voice Conversion) model
for authorized, real-time voice conversion with w-okada VCClient and RVC.

Only text is provided here. The speaker must give explicit permission before recording
(see `recording_instructions.md`).

## Contents

```
voice_dataset_materials/
├── README.md                     this file
├── recording_instructions.md     setup, consent statement, how to record
├── sources.md                    sources, licences, attribution, substitutions
├── dataset_manifest.csv          one row per prompt (849 rows)
├── training/
│   ├── 01_cmu_arctic.txt                 Part 1
│   ├── 02_harvard_sentences.txt          Part 2 (original sentences that replace the Harvard Sentences)
│   ├── 03_conversational_sentences.txt   Part 3
│   ├── 04_narration.txt                  Part 4
│   ├── 05_unscripted_prompts.txt         Part 5
│   └── complete_training_script.txt      Parts 1 to 5 in one file, ready to read
└── evaluation/
    └── evaluation_script.txt             separate test script, no training sentences
```

## How to use

1. The speaker reads and signs the consent statement in `recording_instructions.md`.
2. Set up the room and microphone as described there (WAV, mono, 48 kHz, 16-bit or 24-bit).
3. Record `training/complete_training_script.txt` from top to bottom. It contains all five
   parts and the break points. The five numbered files hold the same text, one part per file.
4. Record `evaluation/evaluation_script.txt` with the same setup. Keep these files apart.
5. Train RVC on the training recordings only. Use the evaluation recordings as input to test
   the finished model in VCClient, or to compare model versions.

## Training script: 60.7 minutes

Durations use 140 words per minute. This rate already includes normal pauses between sentences.
Each unscripted prompt counts as 60 seconds of free speech (30 seconds in the evaluation script).

| Section | Target | Prompts | Words | Estimated time |
|---|---:|---:|---:|---:|
| 1. CMU ARCTIC sentences | 20 min | 314 | 2806 | 20.0 min |
| 2. Phonetically balanced sentences (original; replace the Harvard Sentences) | 10 min | 164 | 1403 | 10.0 min |
| 3. Conversational sentences (Tatoeba CC0 + original supplement) | 15 min | 239 | 2196 | 15.7 min |
| 4. Continuous narration and dialogue | 5 min | 6 passages | 695 | 5.0 min |
| 5. Unscripted conversational prompts | 10 min | 10 | free speech | 10.0 min |
| **Total** | **60 min** | **733** | **7100 scripted** | **60.7 min** |

Plan about 90 minutes of real time for breaks and repeated sentences.

## Evaluation script: 10.5 minutes

| Section | Prompts | Words | Estimated time |
|---|---:|---:|---:|
| 1. CMU ARCTIC sentences | 43 | 405 | 2.9 min |
| 2. Phonetically balanced sentences (original) | 33 | 274 | 2.0 min |
| 3. Conversational sentences | 36 | 378 | 2.7 min |
| 4. Narration and dialogue | 2 passages | 268 | 1.9 min |
| 5. Unscripted prompts | 2 | free speech | 1.0 min |
| **Total** | **116** | **1325 scripted** | **10.5 min** |

No evaluation sentence appears in the training script. The evaluation narration comes from a
different story than the training narration.

## Source distribution

| Source | Licence | Training prompts (words) | Evaluation prompts (words) |
|---|---|---:|---:|
| CMU ARCTIC | Public domain text; free-use licence, (c) 2003 Carnegie Mellon University | 314 (2806) | 43 (405) |
| Tatoeba, English CC0 subset | CC0 1.0 | 206 (1855) | 27 (278) |
| Original text for this project | CC0 1.0 | 207 (2007) | 44 (415) |
| Project Gutenberg eBook #48320 (A. Conan Doyle) | Public domain in the USA | 6 (695) | 2 (268) |

**Substitution:** the Harvard Sentences are not included. Their redistribution rights are unclear, so
Part 2 uses original sentences written in the same style. The file keeps the requested name
`02_harvard_sentences.txt`. Details and attribution are in `sources.md`.

## Manifest columns

`dataset_manifest.csv` is UTF-8, comma-separated, with a header row.

| Column | Meaning |
|---|---|
| `prompt_id` | Unique ID. `TR-` = training, `EV-` = evaluation. `ARC`, `PHB`, `CNV`, `NAR`, `UNS` = section (`PHB` = phonetically balanced, Part 2). |
| `text` | The exact text to read (or the prompt to answer, for `UNS` rows). |
| `source` | Where the text comes from. |
| `source_ref` | ID inside the source: ARCTIC prompt ID, Tatoeba sentence number, story title, or a note for original text. |
| `category` | `phonetically_balanced_sentence`, `conversational_statement` / `_question` / `_command` / `_exclamation`, `numbers_dates`, `expressive`, `phonetic_supplement`, `narration_dialogue`, `unscripted_prompt`. |
| `style_hint` | Speaking style for expressive sentences and unscripted prompts. Empty for other rows. |
| `license` | Licence of the text. |
| `word_count` | Number of words in `text`. |
| `est_duration_sec` | Words ÷ 140 × 60. For unscripted prompts: the target speaking time (60 or 30 seconds). |
| `split` | `training` or `evaluation`. |

The same prompt IDs appear in [square brackets] in every script file.

## Quality validation (run on the final files)

**Duplicates and overlap**

- Unique prompt IDs: 849 of 849 rows.
- Exact duplicate texts in the whole dataset: 0.
- Near-duplicates between training and evaluation: 0.
- Near-duplicates inside one split: 0.
- Every manifest row appears in the matching script file. No evaluation sentence text appears
  in the training script.
- Original Part 2 sentences that are near-duplicates of any of the 720 Harvard Sentences: 0.
- Empty or placeholder texts: 0.

A "near-duplicate" here means: the same words after removing case and punctuation, one sentence
contained in another, or at least half of the content words shared.

**Phonetic and vocabulary coverage** (pronunciations from the CMU Pronouncing Dictionary)

- Phonemes: training covers 39 of 39 English phonemes (ARPAbet set). Evaluation covers 39 of 39.
- Rarest phonemes in training (count): ZH (34), OY (71), UH (150), JH (160), TH (190).
- Distinct phoneme pairs (diphones, counted across word borders) in training: 1,127. This is 92%
  of the 1,222 diphones found in the full 1,132-sentence CMU ARCTIC list.
- 100% of the diphones in the evaluation script also occur in training.
- Training vocabulary: 2,082 different words in 7,113 word tokens. Evaluation: 643 different
  words in 1,329 tokens.
- Seven old-fashioned words in the training narration are not in the dictionary (billycock, clew,
  commissionaire, Goodge, jollification, roughs, tallish). They are explained in the script header
  where needed and are not counted in the phoneme numbers.

**Variety**

- Sentence types in the 717 single training sentences (Parts 1 to 3): 578 statements,
  62 questions, 63 commands, 14 exclamations. Part 4 adds more questions inside dialogue.
- Sentence lengths in the same set: 70 with 1 to 5 words, 377 with 6 to 9 words, 269 with
  10 to 14 words, 1 with 15 or more words. Part 4 adds long, continuous paragraphs.
- 15 training sentences with spoken numbers, dates, times, and prices.
- 15 training sentences with style hints (excited, calm, annoyed, apologetic, and others).
- 10 unscripted prompts, each with a different suggested style (storytelling, teaching,
  persuasive, and others).

**Known limits**

- Statements dominate, as in most read-speech sets. The unscripted part adds natural variety.
- Part 2 is new text, not a standard test set. It was checked for phoneme coverage, but it has
  not been used in published speech research like the Harvard Sentences.
- CMU ARCTIC and Sherlock Holmes text is from books of about 1890 to 1920, so some wording is
  old-fashioned.
- Duration numbers are estimates. Real recording length depends on the speaker.

## Rebuilding

The two scripts in `../tools/` rebuild these files from the downloaded sources:
`select_sentences.py` (filtering and selection) and `build_dataset.py` (files, manifest, checks).
The final selection is saved in `../tools/selection.json`. The original Part 2 sentences are in
`../tools/original_balanced_sentences.txt`.
