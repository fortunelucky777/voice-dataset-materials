#!/usr/bin/env python3
"""Stage 2: build all deliverables from selection.json and the downloaded sources.

Usage: python3 -I build.py <download_dir> <selection.json> <output_dir>
"""
import collections, csv, io, json, os, random, re, sys

DL, SEL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
WPM = 140
ACCESS_DATE = "2026-12-23"

# ------------------------------------------------------------------ helpers
PRON = {}
for line in open(f"{DL}/cmudict/cmudict.dict", encoding="utf-8"):
    line = line.split(" #")[0].strip()
    if not line:
        continue
    w, *ph = line.split()
    if "(" in w:
        continue
    PRON[w] = [re.sub(r"\d", "", p) for p in ph]


def tokens(text):
    t = text.lower().replace("’", "'").replace("‘", "'")
    t = re.sub(r"\([a-z ]+\)", " ", t) if False else t
    t = re.sub(r"[^a-z' -]", " ", t)
    out = []
    for w in t.replace("-", " ").split():
        w = w.strip("'")
        if w:
            out.append(w)
    return out


def pron(w):
    if w in PRON:
        return PRON[w]
    if w.endswith("'s") and w[:-2] in PRON:
        return PRON[w[:-2]] + ["Z"]
    if w.endswith("s'") and w[:-1] in PRON:
        return PRON[w[:-1]]
    return None


def phones(text):
    seq, oov = [], []
    for w in tokens(text):
        p = pron(w)
        if p is None:
            oov.append(w)
            seq.append("#")
        else:
            seq.extend(p)
    return seq, oov


def diphones(seq):
    return [(a, b) for a, b in zip(seq, seq[1:]) if a != "#" and b != "#"]


def nwords(text):
    return sum(1 for w in text.split() if re.search(r"[A-Za-z0-9]", w))


def dur(words):
    return round(words / WPM * 60, 1)


STOP = set("a an the of to in on at is are was were be been am i you he she it we they my your his her its our their "
           "and or but that this for with as do does did not have has had will would can could me him them us".split())


def norm(text):
    return " ".join(tokens(text))


def content_set(text):
    return {w for w in tokens(text) if w not in STOP}


def near_dup(a, b):
    na, nb = norm(a), norm(b)
    if na == nb:
        return True
    if len(na) > 12 and len(nb) > 12 and (na in nb or nb in na):
        return True
    ca, cb = content_set(a), content_set(b)
    if len(ca) >= 3 and len(cb) >= 3 and len(ca & cb) / len(ca | cb) >= 0.5:
        return True
    return bool(ca) and ca == cb


IMPER = set("please don't let's let come go take give tell show look listen stop wait keep be try put turn open "
            "close call ask bring get make help never remember stay sit stand hold have leave read write say speak "
            "watch use check pick send follow enjoy feel hurry think imagine forget pass meet wake find start eat "
            "drink buy pay move run walk drive relax calm count shake fill place crack slash burn dunk dig crouch see "
            "mend hoist screen draw drop sell nudge raise pile type tear shh excuse describe consider thanks "
            "hang pour push wash choose fold stack jump dry cut lift mix spread grab tie sweep park oil rinse peel "
            "knock lock throw chill join measure scrub water store catch toast fetch zip gather share mash "
            "slide pluck press twist shape feed".split())


def sent_type(text):
    t = text.rstrip('"')
    if t.endswith("?"):
        return "question"
    if t.endswith("!"):
        return "exclamation"
    tk = tokens(text)
    if tk and tk[0] in IMPER:
        return "command"
    return "statement"


# ------------------------------------------------------------------ sources
sel = json.load(open(SEL))

L_ARC = "Public domain text; CMU ARCTIC prompt list (c) 2003 Carnegie Mellon University, free-use licence"
L_HVD = "No formal licence; IEEE Std 297-1969 Appendix C; widely treated as public domain"
L_TAT = "CC0 1.0"
L_ORG = "CC0 1.0 (original text written for this project)"
L_GUT = "Public domain in the USA (first published 1892)"

S_ARC = "CMU ARCTIC"
S_HVD = "Harvard Sentences"
S_TAT = "Tatoeba (English, CC0 subset)"
S_ORG = "Original (this project)"
S_GUT = "Project Gutenberg eBook #48320"

# original supplement: numbers, dates, common expressions, speaking styles
SUPP_TRAIN = [
    ("numbers_dates", "", "My phone number is five five five, zero one four two."),
    ("numbers_dates", "", "The meeting starts at nine thirty on Tuesday morning."),
    ("numbers_dates", "", "She was born on the twenty-first of March, nineteen ninety-eight."),
    ("numbers_dates", "", "That comes to forty-seven dollars and sixty cents, please."),
    ("numbers_dates", "", "Our flight leaves at a quarter past six on Friday, August the twelfth."),
    ("numbers_dates", "", "Count with me: one, two, three, four, five, six, seven, eight, nine, ten."),
    ("numbers_dates", "", "Roughly three thousand people came to the concert last weekend."),
    ("numbers_dates", "", "It was minus fifteen degrees outside when we woke up."),
    ("numbers_dates", "", "He finished the race in second place, just behind the champion."),
    ("numbers_dates", "", "Is the appointment on Wednesday the thirtieth or Thursday the thirty-first?"),
    ("numbers_dates", "", "Two thirds of the class passed with a score above eighty percent."),
    ("numbers_dates", "", "In January and February, the days here are short and cold."),
    ("numbers_dates", "", "We moved into this house in October of two thousand and eleven."),
    ("numbers_dates", "", "Take bus number sixteen and get off at the fourth stop."),
    ("numbers_dates", "", "The recipe needs one and a half cups of flour and a pinch of salt."),
    ("expressive", "excited", "Oh wow, I can't believe we actually won!"),
    ("expressive", "warm", "Thank you so much; that really means a lot to me."),
    ("expressive", "doubtful", "Hmm, I'm not sure that's such a good idea."),
    ("expressive", "surprised", "Wait, what? Are you serious right now?"),
    ("expressive", "apologetic", "Sorry about that; it was completely my fault."),
    ("expressive", "urgent", "Hurry up, or we're going to miss the train!"),
    ("expressive", "polite", "Excuse me, could you tell me where the nearest pharmacy is?"),
    ("expressive", "calm", "No worries, take your time; there's no rush at all."),
    ("expressive", "annoyed", "Ugh, I've been stuck in traffic for over an hour."),
    ("expressive", "cheerful", "Happy birthday! I hope you have a wonderful day."),
    ("expressive", "amused", "Long story short, we ended up laughing about the whole thing."),
    ("expressive", "quiet", "To be honest, I'm a little nervous about tomorrow."),
    ("expressive", "announcer", "Good morning, everyone, and welcome to the show!"),
    ("expressive", "whisper-soft", "Shh, keep your voice down; the baby is sleeping."),
    ("expressive", "relaxed", "Well, better late than never, I suppose."),
    ("phonetic_supplement", "", "We usually measure the garage before making any big decision."),
    ("phonetic_supplement", "", "It was a pleasure to watch television in such a casual, leisurely way."),
    ("phonetic_supplement", "", "The boy's voice was full of joy as he pointed at the noisy toy."),
]
SUPP_EVAL = [
    ("numbers_dates", "", "The train to the coast departs at seven forty-five from platform nine."),
    ("numbers_dates", "", "Her birthday is on the third of November, the same day as mine."),
    ("numbers_dates", "", "That will be twenty-two dollars and ninety-nine cents altogether."),
    ("numbers_dates", "", "Please call me back at five five five, zero one nine eight."),
    ("expressive", "excited", "Yes! That's exactly what I was hoping for!"),
    ("expressive", "worried", "Oh no, I think I left my keys at the office."),
    ("expressive", "polite", "Could you say that again a little more slowly, please?"),
    ("numbers_dates", "", "Thursday, the fourteenth of May, was the warmest day of the year."),
    ("phonetic_supplement", "", "On an unusual occasion, we enjoy a treasure hunt by the oyster bay."),
]

# unscripted prompts: (style hint, target seconds, prompt)
UNS_TRAIN = [
    ("relaxed, everyday", 60,
     "Describe a normal weekday for you, from the moment you wake up until you go to bed. "
     "What do you enjoy most, and what would you change?"),
    ("storytelling", 60,
     "Tell the story of a trip or journey you remember well. Where did you go, who was with you, "
     "and what happened that you still think about?"),
    ("clear, step by step", 60,
     "Explain how to cook a meal you know well, as if the listener has never cooked before. "
     "Name the ingredients and go through each step in order."),
    ("enthusiastic", 60,
     "Talk about a film, book, game, or show you enjoyed recently. What is it about, and why would "
     "you recommend it to a friend?"),
    ("warm, descriptive", 60,
     "Describe the place where you grew up. What did it look like, sound like, and smell like? "
     "Which places there were important to you?"),
    ("animated, a little annoyed", 60,
     "Talk about something small that annoyed you recently, such as a delay, a broken device, or bad "
     "weather. What happened, and how did you deal with it?"),
    ("patient, teaching", 60,
     "Pick a hobby or skill you know well and teach it to a complete beginner. What should they "
     "do first, and what mistakes should they avoid?"),
    ("thoughtful, slower", 60,
     "What are you looking forward to in the next year? Talk about your plans, your hopes, and "
     "anything you feel unsure about."),
    ("persuasive", 60,
     "Is it better to live in a big city or in the countryside? Give your opinion and argue for it "
     "with reasons and examples from your own life."),
    ("lively, laughing if it comes naturally", 60,
     "Tell a story about a time something funny or surprising happened to you or to someone you "
     "know. Set the scene, then tell it the way you would tell a friend."),
]
UNS_EVAL = [
    ("relaxed, descriptive", 30,
     "Describe the room you are sitting in right now. What can you see, and what do you like or "
     "dislike about it?"),
    ("friendly", 30,
     "What was the best thing you ate this week? Say where you had it and why you liked it."),
]
UNS_RESERVE = [
    "If you had a free day with no duties at all, how would you spend it?",
    "Describe a person who had a strong, positive effect on your life.",
    "Explain the rules of a sport or game you like.",
    "What is a piece of technology you could not live without, and why?",
    "Talk about the weather and the seasons where you live. Which season do you like best?",
    "Describe your favourite place to relax and what you do there.",
]


def clean_gut(t):
    t = t.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    t = t.replace("—", " -- ").replace("_", "")
    return re.sub(r"\s+", " ", t).strip()


def gut_paragraphs(start_marker, first_words, last_words):
    raw = open(f"{DL}/gut/48320.txt", encoding="utf-8").read().replace("\r", "")
    body = raw[raw.index("*** START OF"):raw.index("*** END OF")]
    i = body.rindex(start_marker)
    paras = [clean_gut(p) for p in re.split(r"\n\s*\n", body[i:]) if p.strip()]
    a = next(k for k, p in enumerate(paras) if p.startswith(first_words))
    b = next(k for k, p in enumerate(paras) if k >= a and p.endswith(last_words))
    return paras[a:b + 1]


NAR_TRAIN = gut_paragraphs("THE ADVENTURE OF THE BLUE CARBUNCLE", "I had called upon my friend",
                           "Christmas goose.\"")
NAR_EVAL = gut_paragraphs("THE ADVENTURE OF THE COPPER BEECHES", "It was a cold morning of the early spring",
                          "novel and of interest.\"")


def chunk(paras, min_words=40):
    out, cur = [], []
    for p in paras:
        cur.append(p)
        if sum(nwords(x) for x in cur) >= min_words:
            out.append(cur)
            cur = []
    if cur:
        if out:
            out[-1].extend(cur)
        else:
            out.append(cur)
    return out


# ------------------------------------------------------------------ rows
rows = []  # dict rows for manifest


def add(pid, text, source, ref, category, lic, split, section, style="", secs=None, paras=None):
    w = nwords(text)
    rows.append(dict(prompt_id=pid, text=text, source=source, source_ref=ref, category=category, license=lic,
                     word_count=w, est_duration_sec=secs if secs is not None else dur(w), split=split,
                     section=section, style=style, paras=paras))


def harv_ref(i):
    m = re.match(r"H(\d+)-(\d+)", i)
    return f"List {int(m.group(1))}, sentence {int(m.group(2))}"


# Original phonetically balanced sentences. They replace the Harvard Sentences, whose rights are unclear.
PB_ALL = [l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                               "original_balanced_sentences.txt"), encoding="utf-8") if l.strip()]
PB = {"train": [], "eval": []}
_w = {"train": 0, "eval": 0}
for _i, _t in enumerate(PB_ALL):
    _s = "eval" if _i % 6 == 5 else "train"
    if _w[_s] < {"train": 1400, "eval": 270}[_s]:
        PB[_s].append(_t)
        _w[_s] += nwords(_t)

# the original sentences must not copy any Harvard sentence
HARVARD_ALL = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip() for x in
               re.findall(r"<li>(.*?)</li>", open(f"{DL}/harvard/harvard.html", encoding="utf-8",
                                                  errors="replace").read(), flags=re.S)]
HARVARD_OVERLAP = [(a, b) for a in PB_ALL for b in HARVARD_ALL if near_dup(a, b)]

rng = random.Random(20261223)
for split, P in (("train", "TR"), ("eval", "EV")):
    full = "training" if split == "train" else "evaluation"
    for k, c in enumerate(sel["arctic"][split], 1):
        add(f"{P}-ARC-{k:03d}", c["text"], S_ARC, c["id"], "phonetically_balanced_sentence", L_ARC, full, "arctic")
    for k, text in enumerate(PB[split], 1):
        add(f"{P}-PHB-{k:03d}", text, S_ORG, "phonetically balanced set (replaces Harvard Sentences)",
            "phonetically_balanced_sentence", L_ORG, full, "harvard")
    tat = list(sel["tatoeba"][split])
    rng.shuffle(tat)
    k = 0
    for c in tat:
        k += 1
        add(f"{P}-CNV-{k:03d}", c["text"], S_TAT, f"sentence #{c['id']}", "conversational_" + sent_type(c["text"]),
            L_TAT, full, "conversational")
    for cat, style, text in (SUPP_TRAIN if split == "train" else SUPP_EVAL):
        k += 1
        add(f"{P}-CNV-{k:03d}", text, S_ORG, "supplement", cat, L_ORG, full, "conversational", style=style)
    story = "The Adventure of the Blue Carbuncle" if split == "train" else "The Adventure of the Copper Beeches"
    for k, ch in enumerate(chunk(NAR_TRAIN if split == "train" else NAR_EVAL), 1):
        add(f"{P}-NAR-{k:02d}", " ".join(ch), S_GUT, f"A. Conan Doyle, {story}", "narration_dialogue", L_GUT, full,
            "narration", paras=ch)
    for k, (style, secs, text) in enumerate(UNS_TRAIN if split == "train" else UNS_EVAL, 1):
        add(f"{P}-UNS-{k:02d}", text, S_ORG, "unscripted prompt", "unscripted_prompt", L_ORG, full, "unscripted",
            style=style, secs=float(secs))

# ------------------------------------------------------------------ validation
problems = []
ids = [r["prompt_id"] for r in rows]
if len(ids) != len(set(ids)):
    problems.append("duplicate prompt IDs")
scripted = [r for r in rows if r["section"] != "unscripted"]
seen = {}
exact_dups = []
for r in rows:
    k = norm(r["text"])
    if k in seen:
        exact_dups.append((seen[k], r["prompt_id"]))
    seen[k] = r["prompt_id"]
tr = [r for r in rows if r["split"] == "training"]
ev = [r for r in rows if r["split"] == "evaluation"]
cross_near = [(a["prompt_id"], b["prompt_id"]) for b in ev for a in tr if near_dup(a["text"], b["text"])]
within_near = []
for grp in (tr, ev):
    for i, a in enumerate(grp):
        for b in grp[i + 1:]:
            if near_dup(a["text"], b["text"]):
                within_near.append((a["prompt_id"], b["prompt_id"]))
if HARVARD_OVERLAP:
    problems.append(f"original sentences too close to Harvard sentences: {HARVARD_OVERLAP}")
if exact_dups:
    problems.append(f"exact duplicates: {exact_dups}")
if cross_near:
    problems.append(f"train/eval near duplicates: {cross_near}")
if within_near:
    problems.append(f"within-split near duplicates: {within_near}")
for r in rows:
    if not r["text"].strip() or re.search(r"\b(TODO|TBD|lorem|placeholder)\b", r["text"], re.I):
        problems.append(f"placeholder text in {r['prompt_id']}")

ALL_PH = sorted({p for v in PRON.values() for p in v})


def coverage(rs):
    ph, di, vocab, oov, ntok = collections.Counter(), collections.Counter(), collections.Counter(), set(), 0
    for r in rs:
        seq, o = phones(r["text"])
        oov.update(o)
        ph.update(p for p in seq if p != "#")
        di.update(diphones(seq))
        tk = tokens(r["text"])
        vocab.update(tk)
        ntok += len(tk)
    return ph, di, vocab, oov, ntok


# reference diphone inventory: the whole CMU ARCTIC prompt list (designed for diphone coverage)
ref_di = collections.Counter()
for line in open(f"{DL}/arctic/cmuarctic.data", encoding="latin-1"):
    m = re.match(r'\(\s*arctic_[ab]\d+\s+"(.*)"\s*\)', line.strip())
    if m:
        ref_di.update(diphones(phones(m.group(1))[0]))

cov = {}
for name, rs in (("training", [r for r in tr if r["section"] != "unscripted"]),
                 ("evaluation", [r for r in ev if r["section"] != "unscripted"])):
    ph, di, vocab, oov, ntok = coverage(rs)
    cov[name] = dict(ph=ph, di=di, vocab=vocab, oov=oov, ntok=ntok)

SECTIONS = [("arctic", "CMU ARCTIC sentences", 20), ("harvard", "Phonetically balanced sentences (original; replaces Harvard Sentences)", 10),
            ("conversational", "Conversational sentences (Tatoeba CC0 + original supplement)", 15),
            ("narration", "Continuous narration and dialogue", 5), ("unscripted", "Unscripted conversational prompts", 10)]


def stats(split, section):
    rs = [r for r in rows if r["split"] == split and r["section"] == section]
    return len(rs), sum(r["word_count"] for r in rs), sum(r["est_duration_sec"] for r in rs) / 60


def mins(x):
    return f"{x:.1f}"


# ------------------------------------------------------------------ writers
os.makedirs(f"{OUT}/training", exist_ok=True)
os.makedirs(f"{OUT}/evaluation", exist_ok=True)

RULE = "=" * 78
READ_RULES = """HOW TO READ
- Read only the sentence text. Do not read the IDs in [square brackets].
- Words in (round brackets) are style hints. Do not read them aloud.
- Read at your normal pace, in your natural voice and accent.
- Leave about one second of silence between sentences.
- If you make a mistake, pause, then read the whole sentence again.
- Take a short break and drink water at every BREAK line."""


def fmt_line(r):
    hint = f"({r['style']}) " if r["style"] and r["section"] != "unscripted" else ""
    return f"[{r['prompt_id']}] {hint}{r['text']}"


def section_body(split, section):
    rs = [r for r in rows if r["split"] == split and r["section"] == section]
    out = []
    if section == "narration":
        for r in rs:
            out.append(f"[{r['prompt_id']}]")
            for p in r["paras"]:
                out.append(p)
                out.append("")
        return out
    if section == "unscripted":
        for r in rs:
            out.append(f"[{r['prompt_id']}] Speak for about {int(r['est_duration_sec'])} seconds. "
                       f"Suggested style: {r['style']}.")
            out.append(f"    {r['text']}")
            out.append("")
        return out
    if section == "conversational":
        a = [r for r in rs if r["source"] == S_TAT or r["category"] == "phonetic_supplement"]
        nd = [r for r in rs if r["category"] == "numbers_dates"]
        ex = [r for r in rs if r["category"] == "expressive"]
        out.append("-- Everyday sentences --")
        out += [fmt_line(r) for r in a]
        out += ["", "-- Numbers, dates, and times --"] + [fmt_line(r) for r in nd]
        out += ["", "-- Expressive sentences (follow the style hint in round brackets) --"] + [fmt_line(r) for r in ex]
        return out
    lines = [fmt_line(r) for r in rs]
    if section == "arctic" and split == "training":
        half = len(lines) // 2
        lines = lines[:half] + ["", "----- BREAK: rest for one or two minutes, drink some water -----", ""] + lines[half:]
    return out + lines


SEC_NOTE = {
    "arctic": f"Source: {S_ARC} prompt list (festvox.org). Licence: {L_ARC}.\n"
              "These sentences come from old books. Some are questions printed without a question mark.\n"
              "Read each one as a plain, clear sentence.",
    "harvard": f"Source: {S_ORG}. Licence: {L_ORG}.\n"
               "These short sentences were written for this dataset in the style of the Harvard Sentences.\n"
               "They replace the Harvard Sentences, which have no clear licence (see sources.md).\n"
               "Read them clearly and evenly.",
    "conversational": f"Sources: {S_TAT}, licence {L_TAT}; plus original sentences, licence {L_ORG}.\n"
                      "Read these as you would say them in a real conversation. Let questions sound like questions\n"
                      "and let exclamations have energy.",
    "narration": f"Source: {S_GUT}, 'Adventures of Sherlock Holmes' by Arthur Conan Doyle. Licence: {L_GUT}.\n"
                 "Read this like an audiobook. Keep going through small slips. Change your voice a little for\n"
                 "each speaker if that feels natural. The text is from 1892, so a few words are old-fashioned.\n"
                 "Say them the way that feels natural to you. Examples: 'clew' is an old spelling of 'clue';\n"
                 "a 'billycock' is a kind of hat; a 'commissionaire' is a uniformed doorman; 'jollification'\n"
                 "means a party.",
    "unscripted": f"Source: {S_ORG}. Licence: {L_ORG}.\n"
                  "Do not read the prompts aloud. Read each prompt silently, think for a few seconds, then speak\n"
                  "freely in your own words for the stated time. There are no right answers. Pauses, 'um', and\n"
                  "laughter are fine. Never share private details such as addresses, passwords, or full names.",
}
FILES = {"arctic": "01_cmu_arctic.txt", "harvard": "02_harvard_sentences.txt",
         "conversational": "03_conversational_sentences.txt", "narration": "04_narration.txt",
         "unscripted": "05_unscripted_prompts.txt"}


def sec_header(split, section, title, part=None):
    n, w, m = stats(split, section)
    unit = "prompts" if section == "unscripted" else ("passages" if section == "narration" else "sentences")
    head = f"PART {part}: {title.upper()}" if part else title.upper()
    wl = f"{n} {unit}, about {mins(m)} minutes of speech" if section == "unscripted" else \
        f"{n} {unit}, {w} words, about {mins(m)} minutes at {WPM} words per minute"
    return [RULE, head, wl, RULE, SEC_NOTE[section], ""]


def write(path, lines):
    with open(f"{OUT}/{path}", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines).rstrip("\n") + "\n")


for sec, title, _ in SECTIONS:
    lines = sec_header("training", sec, title) + [READ_RULES, ""] + section_body("training", sec)
    if sec == "unscripted":
        lines += ["-- Reserve prompts (use these if you finish early or dislike a prompt above) --"]
        lines += [f"  * {p}" for p in UNS_RESERVE]
    write(f"training/{FILES[sec]}", lines)

tot_w = sum(r["word_count"] for r in tr if r["section"] != "unscripted")
tot_m = sum(r["est_duration_sec"] for r in tr) / 60
lines = [RULE, "COMPLETE TRAINING SCRIPT - ENGLISH VOICE DATASET FOR RVC", RULE,
         f"Total: {len(tr)} prompts, {tot_w} scripted words, about {mins(tot_m)} minutes of speech.",
         "Plan about 90 minutes for the session, including breaks and repeated sentences.",
         "", "BEFORE YOU START",
         "- Record only if you have given your written permission (see recording_instructions.md).",
         "- Use a quiet room. Turn off fans, phones, and notifications.",
         "- Record WAV, mono, 48 kHz, 16-bit or 24-bit.",
         "- Keep the same distance from the microphone (about 15 to 20 cm) for the whole session.",
         "- Do a 10-second test recording and listen to it before you begin.", "", READ_RULES, "",
         "SESSION PLAN"]
for i, (sec, title, target) in enumerate(SECTIONS, 1):
    n, w, m = stats("training", sec)
    lines.append(f"  Part {i}: {title} - about {mins(m)} min")
lines.append("")
for i, (sec, title, _) in enumerate(SECTIONS, 1):
    lines += sec_header("training", sec, title, part=i) + section_body("training", sec)
    if i < len(SECTIONS):
        lines += ["", "----- BREAK: rest for one or two minutes, drink some water -----", ""]
lines += ["-- Reserve prompts (use these if you finish early or dislike a prompt above) --"]
lines += [f"  * {p}" for p in UNS_RESERVE]
lines += ["", RULE, "END OF TRAINING SCRIPT. Thank you. Save your recordings and make a backup copy.", RULE]
write("training/complete_training_script.txt", lines)

ev_w = sum(r["word_count"] for r in ev if r["section"] != "unscripted")
ev_m = sum(r["est_duration_sec"] for r in ev) / 60
lines = [RULE, "EVALUATION SCRIPT - ENGLISH VOICE DATASET FOR RVC", RULE,
         f"Total: {len(ev)} prompts, {ev_w} scripted words, about {mins(ev_m)} minutes of speech.",
         "No sentence in this script appears in the training script.",
         "Do NOT use these recordings for training. Keep them apart, in their own folder, for testing the model.",
         "Record with the same microphone, room, and settings as the training session.", "", READ_RULES, ""]
for i, (sec, title, _) in enumerate(SECTIONS, 1):
    t = title.replace("Unscripted conversational prompts", "Unscripted prompts")
    lines += sec_header("evaluation", sec, t, part=i) + section_body("evaluation", sec) + [""]
lines += [RULE, "END OF EVALUATION SCRIPT.", RULE]
write("evaluation/evaluation_script.txt", lines)

# manifest
with open(f"{OUT}/dataset_manifest.csv", "w", encoding="utf-8", newline="") as f:
    wtr = csv.writer(f, lineterminator="\n")
    wtr.writerow(["prompt_id", "text", "source", "source_ref", "category", "style_hint", "license", "word_count",
                  "est_duration_sec", "split"])
    for r in rows:
        wtr.writerow([r["prompt_id"], r["text"], r["source"], r["source_ref"], r["category"], r["style"],
                      r["license"], r["word_count"], r["est_duration_sec"], r["split"]])

# ------------------------------------------------------------------ report numbers
rep = io.StringIO()


def P(*a):
    print(*a, file=rep)


P("| Section | Target | Prompts | Words | Estimated time |")
P("|---|---:|---:|---:|---:|")
for sec, title, target in SECTIONS:
    n, w, m = stats("training", sec)
    wtxt = f"{w} (prompt text)" if sec == "unscripted" else str(w)
    P(f"| {title} | {target} min | {n} | {wtxt} | {mins(m)} min |")
P(f"| **Training total** | **60 min** | **{len(tr)}** | **{tot_w} scripted** | **{mins(tot_m)} min** |")
TABLE_TRAIN = rep.getvalue()
rep = io.StringIO()
P("| Section | Prompts | Words | Estimated time |")
P("|---|---:|---:|---:|")
for sec, title, target in SECTIONS:
    n, w, m = stats("evaluation", sec)
    wtxt = f"{w} (prompt text)" if sec == "unscripted" else str(w)
    P(f"| {title} | {n} | {wtxt} | {mins(m)} min |")
P(f"| **Evaluation total** | **{len(ev)}** | **{ev_w} scripted** | **{mins(ev_m)} min** |")
TABLE_EVAL = rep.getvalue()

rep = io.StringIO()
src_ct = collections.OrderedDict()
for r in rows:
    k = (r["source"], r["license"])
    d = src_ct.setdefault(k, {"training": [0, 0], "evaluation": [0, 0]})
    d[r["split"]][0] += 1
    d[r["split"]][1] += r["word_count"]
P("| Source | Licence | Training prompts (words) | Evaluation prompts (words) |")
P("|---|---|---:|---:|")
for (s, l), d in src_ct.items():
    P(f"| {s} | {l} | {d['training'][0]} ({d['training'][1]}) | {d['evaluation'][0]} ({d['evaluation'][1]}) |")
TABLE_SRC = rep.getvalue()

sent_rows = [r for r in tr if r["section"] in ("arctic", "harvard", "conversational")]
types = collections.Counter(sent_type(r["text"]) for r in sent_rows)
lens = collections.Counter("1-5 words" if r["word_count"] <= 5 else "6-9 words" if r["word_count"] <= 9
                           else "10-14 words" if r["word_count"] <= 14 else "15+ words" for r in sent_rows)
c = cov["training"]
e = cov["evaluation"]
ph_tr = [p for p in ALL_PH if c["ph"][p] > 0]
rare = sorted(ALL_PH, key=lambda p: c["ph"][p])[:5]
di_ref_cov = sum(1 for d in ref_di if d in c["di"]) / len(ref_di) * 100
ev_di_in_tr = sum(1 for d in e["di"] if d in c["di"]) / max(1, len(e["di"])) * 100
rep = io.StringIO()
P(f"- Phonemes (ARPAbet set of {len(ALL_PH)}): training covers {len(ph_tr)} of {len(ALL_PH)}; "
  f"evaluation covers {sum(1 for p in ALL_PH if e['ph'][p] > 0)} of {len(ALL_PH)}.")
P(f"- Rarest phonemes in training (count): " + ", ".join(f"{p} ({c['ph'][p]})" for p in rare) + ".")
P(f"- Distinct diphones (phoneme pairs, across word borders) in training: {len(c['di'])}. "
  f"This is {di_ref_cov:.0f}% of the {len(ref_di)} diphones found in the full 1,132-sentence CMU ARCTIC list.")
P(f"- {ev_di_in_tr:.0f}% of the diphones in the evaluation script also occur in training "
  f"({len(e['di'])} distinct diphones in evaluation).")
P(f"- Training vocabulary: {len(c['vocab'])} distinct words in {c['ntok']} word tokens "
  f"(evaluation: {len(e['vocab'])} distinct words in {e['ntok']} tokens).")
P(f"- Words not found in the CMU Pronouncing Dictionary: training {len(c['oov'])}"
  + (f" ({', '.join(sorted(c['oov']))})" if c["oov"] else "") + f"; evaluation {len(e['oov'])}"
  + (f" ({', '.join(sorted(e['oov']))})" if e["oov"] else "") + ". These words are not counted in the phoneme numbers.")
P(f"- Sentence types in the {len(sent_rows)} single training sentences (Parts 1 to 3): "
  + ", ".join(f"{types[k]} {k}s" for k in ("statement", "question", "command", "exclamation")) + ".")
P("- Sentence lengths in the same set: " + ", ".join(f"{lens[k]} with {k}" for k in
                                                     ("1-5 words", "6-9 words", "10-14 words", "15+ words")) + ".")
P(f"- Numbers and dates: {sum(1 for r in tr if r['category'] == 'numbers_dates')} dedicated training sentences; "
  f"expressive styles: {sum(1 for r in tr if r['category'] == 'expressive')} training sentences with style hints.")
COVERAGE = rep.getvalue()

rep = io.StringIO()
P(f"- Unique prompt IDs: {len(set(ids))} of {len(ids)} rows.")
P(f"- Exact duplicate texts (all rows, both splits): {len(exact_dups)}.")
P(f"- Near-duplicates between training and evaluation: {len(cross_near)}.")
P(f"- Near-duplicates inside one split: {len(within_near)}.")
P(f"- Original balanced sentences that are near-duplicates of any of the {len(HARVARD_ALL)} Harvard Sentences: "
  f"{len(HARVARD_OVERLAP)}.")
P(f"- Placeholder or empty texts: {sum(1 for p in problems if 'placeholder' in p)}.")
VALID = rep.getvalue()

json.dump(dict(TABLE_TRAIN=TABLE_TRAIN, TABLE_EVAL=TABLE_EVAL, TABLE_SRC=TABLE_SRC, COVERAGE=COVERAGE, VALID=VALID,
               problems=problems,
               counts={f"{s}_{sec}": stats(s, sec) for s in ("training", "evaluation") for sec, _, _ in SECTIONS},
               nar_train_paras=len(NAR_TRAIN), nar_eval_paras=len(NAR_EVAL)),
          open(os.path.join(os.path.dirname(SEL), "report.json"), "w"), indent=1)
print(TABLE_TRAIN, TABLE_EVAL, TABLE_SRC, COVERAGE, VALID, sep="\n")
print("unused balanced sentences:", len(PB_ALL) - len(PB["train"]) - len(PB["eval"]))
print("PROBLEMS:", problems)
