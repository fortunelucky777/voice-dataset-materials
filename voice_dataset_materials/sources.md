# Sources, Licences, and Attribution

All sources were downloaded and checked on **2026-12-23**. Only text was taken.
No audio recordings from any source are included or used.

## Summary

| Source | Licence | Training prompts (words) | Evaluation prompts (words) |
|---|---|---:|---:|
| CMU ARCTIC | Public domain text; prompt list (c) 2003 Carnegie Mellon University, free-use licence | 314 (2806) | 43 (405) |
| Harvard Sentences | No formal licence found (rights unclear) | **not used, replaced** | **not used, replaced** |
| Tatoeba (English, CC0 subset) | CC0 1.0 | 206 (1855) | 27 (278) |
| Original text (this project) | CC0 1.0 | 207 (2007) | 44 (415) |
| Project Gutenberg eBook #48320 | Public domain in the USA (first published 1892) | 6 (695) | 2 (268) |
| Mozilla Common Voice | CC0 1.0 | not used | not used |

The exact source of every prompt is in `dataset_manifest.csv` (columns `source`, `source_ref`, `license`).

## 1. CMU ARCTIC

- **URL:** http://festvox.org/cmu_arctic/cmuarctic.data (HTTP 200; 1,132 prompts)
- **Project page:** http://festvox.org/cmu_arctic/
- **Licence check:** The project page states that the prompts were "carefully selected from
  out-of-copyright texts from Project Gutenberg". The database licence file
  (`cmu_us_bdl_arctic/COPYING`) says the database "is free for use for any purpose (commercial
  or otherwise)". Its conditions are: keep the copyright notice, mark modifications, and do not
  delete the original authors' names.
- **Attribution (required):** CMU ARCTIC databases, Copyright (c) 2003 Carnegie Mellon University.
  Authors: John Kominek and Alan W Black. Reference: J. Kominek and A. W. Black, "CMU ARCTIC
  databases for speech synthesis", Tech Report CMU-LTI-03-177, Carnegie Mellon University, 2003.
- **Use here:** 357 sentences, copied word for word. The original prompt ID (for example
  `arctic_a0003`) is kept in the manifest.
- **Modifications:** None to the text. We selected a subset. The original list prints questions
  without question marks; we left this unchanged and removed most such sentences.

## 2. Harvard Sentences (checked, not used, replaced)

- **URL:** https://www.cs.columbia.edu/~hgs/audio/harvard.html (HTTP 200; 72 lists, 720 sentences)
- **Original publication:** "IEEE Recommended Practice for Speech Quality Measurements",
  *IEEE Transactions on Audio and Electroacoustics*, vol. 17, no. 3, pp. 225-246, 1969,
  Appendix C, "1965 Revised List of Phonetically Balanced Sentences (Harvard Sentences)".
  DOI 10.1109/TAU.1969.1162058 (IEEE Std 297-1969).
- **Licence check:** The page is reachable, but it gives **no licence statement**. The sentences
  come from an IEEE publication. They are often described as public domain, but we found no
  formal dedication or licence that proves this. The redistribution rights are **unclear**.
- **Decision:** **No Harvard sentence is included in this dataset.** The project rule is: when
  redistribution rights are unclear, use a public-domain or original alternative.
- **Substitution:** Part 2 of both scripts uses 197 original sentences (164 training, 33
  evaluation) written for this project and released under CC0 1.0. See section 6.
- **File name:** The requested file name `training/02_harvard_sentences.txt` is kept so that the
  folder structure matches the plan. Its header states that the text is original.

## 3. Tatoeba

- **URL:** https://tatoeba.org/en/downloads (HTTP 200)
- **File used:** https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences_CC0.tsv.bz2
  (HTTP 200; 41,516 English sentences)
- **Licence check:** The downloads page says: "These files are released under CC BY 2.0 FR.
  A part of our sentences are also available under CC0 1.0." The file used here is the dedicated
  CC0 export ("Contains all the sentences available under CC0").
- **Attribution:** CC0 needs no attribution. As a courtesy and for tracing, the Tatoeba sentence
  number is kept in the manifest (for example `sentence #10650513`,
  viewable at `https://tatoeba.org/en/sentences/show/10650513`).
- **Use here:** 233 sentences, word for word.
- **Modifications:** None to the text. Heavy filtering was needed (see "Selection method").

## 4. Mozilla Common Voice (not used)

- **URL:** https://common-voice.github.io/common-voice-docs/en/datasets/ (HTTP 200)
- Common Voice was listed as an optional alternative to Tatoeba. The Tatoeba CC0 file was
  available and large enough, so Common Voice text was not needed. Nothing from Common Voice
  is included. No Common Voice audio was downloaded.

## 5. Project Gutenberg eBook #48320

- **URL:** https://www.gutenberg.org/ebooks/48320 (HTTP 200); plain text from
  https://www.gutenberg.org/ebooks/48320.txt.utf-8
- **Work:** *Adventures of Sherlock Holmes* by Arthur Conan Doyle (first published 1892).
- **Licence check:** The eBook header says it is "for the use of anyone anywhere in the United
  States and most other parts of the world at no cost and with almost no restrictions whatsoever".
  The work is in the public domain in the USA. The author died in 1930, so it is also in the public
  domain in countries with a "life plus 70 years" rule. Check local law elsewhere.
- **Attribution:** Text by Arthur Conan Doyle. Transcription from Project Gutenberg eBook #48320.
  The Project Gutenberg header, footer, and licence text were removed, as the Project Gutenberg
  licence asks when text is reused outside their terms. The name is used here only to credit
  the origin of the transcription.
- **Use here:**
  - Training: opening of "The Adventure of the Blue Carbuncle" (11 paragraphs, 695 words).
  - Evaluation: three paragraphs from "The Adventure of the Copper Beeches" (268 words).
- **Modifications (typography only):** curly quotes changed to straight quotes, long dashes changed
  to ` -- `, italics markers removed, line breaks joined. No words were changed.

## 6. Original text (this project)

Written for this dataset and dedicated to the public domain under CC0 1.0:

- 197 phonetically balanced sentences (164 training, 33 evaluation) that replace the Harvard
  Sentences. They follow the same idea: short, concrete, everyday sentences of about 6 to 10
  words, rich in different consonant and vowel combinations, with statements and commands mixed.
  They were written new, not adapted from the Harvard lists. An automatic check compared every
  one of them with all 720 Harvard Sentences and found 0 near-duplicates. The full pool of 234
  written sentences is in `tools/original_balanced_sentences.txt`; 37 were not needed.
- 33 training and 9 evaluation sentences with numbers, dates, times, prices, common expressions,
  expressive styles, and rare sounds (see "Substitutions and additions").
- 10 training and 2 evaluation unscripted speaking prompts, plus 6 reserve prompts.

## Substitutions and additions

| Item | What was done | Why |
|---|---|---|
| Numbers, dates, expressive styles | 42 original sentences were added inside the conversational section (about 2.4 of its 15.7 training minutes). | The filtered Tatoeba CC0 sentences contain few spoken numbers and dates. Digits such as "3:30" can be read in several ways, so we wrote numbers as words. Style hints give some emotional range. |
| Rare sounds | 3 training and 1 evaluation original sentences with the sounds "zh" (as in *measure*) and "oy" (as in *boy*). | These two sounds were the rarest in the selected text. |
| Common Voice | Not used. | Optional source; Tatoeba CC0 was available. |
| Harvard Sentences (10 training minutes, 2 evaluation minutes) | **Replaced** with 197 original, phonetically balanced sentences under CC0 1.0. | Redistribution rights are unclear: no licence statement on the source page and no formal public-domain dedication found. See section 2. |

No source was unavailable. One source (Harvard Sentences) was fully replaced because of unclear rights.

## Selection method

1. **Safety and naturalness filter (all sources).** Sentences were removed if they contained
   words about violence, death, religion, politics, health problems, alcohol or drugs, insults,
   or dated terms for groups of people. Unusual proper names were removed.
2. **Tatoeba extra filter.** Kept only sentences with 3 to 14 words, plain punctuation, and common
   words (each word appears in at least 30 CC0 sentences). Kept sentences in a conversational form
   (first or second person, a question, an exclamation, or a command).
3. **Phonetic selection.** A greedy search picked sentences that add the rarest phoneme pairs
   (diphones) first. Pronunciations came from the CMU Pronouncing Dictionary
   (https://github.com/cmusphinx/cmudict, BSD-style licence). The dictionary was used for
   analysis only. It is not included here.
4. **Variety quotas (Tatoeba).** Targets for questions, commands, exclamations, and statements, and
   for short, medium, and long sentences.
5. **Duplicate control.** Exact and near-duplicate sentences were rejected across all sources and
   across the training and evaluation splits.
6. **Manual review.** Every selected sentence was read. 178 ARCTIC and Tatoeba sentences were rejected by ID
   (`tools/rejects.txt` in the repository) for odd wording, typos, or unsuitable content.

## Other tools named in this project

RVC (Retrieval-based Voice Conversion) and w-okada VCClient are the intended training and
real-time tools. They are not included here and have their own licences.
