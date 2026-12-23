#!/usr/bin/env python3
"""Stage 1: select sentences from each source. Writes selection.json.

Usage: python3 -I select.py <download_dir> <out_json> [rejects.txt]
"""
import json, re, sys, html, random, collections

DL, OUT = sys.argv[1], sys.argv[2]
REJ = set()
if len(sys.argv) > 3:
    for line in open(sys.argv[3], encoding="utf-8"):
        line = line.split("#")[0].strip()
        if line:
            REJ.add(line)

WPM = 140
import os
TAT_TRAIN = int(os.environ.get('TAT_TRAIN', 1850))
TAT_EVAL = int(os.environ.get('TAT_EVAL', 275))

# ---------------------------------------------------------------- cmudict
PRON = {}
for line in open(f"{DL}/cmudict/cmudict.dict", encoding="utf-8"):
    line = line.split(" #")[0].strip()
    if not line:
        continue
    w, *ph = line.split()
    if "(" in w:
        continue  # keep first pronunciation only
    PRON[w] = [re.sub(r"\d", "", p) for p in ph]


def tokens(text):
    t = text.lower().replace("’", "'").replace("‘", "'")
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
    """Return (phone list with '#' at OOV gaps, oov words)."""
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
    return {(a, b) for a, b in zip(seq, seq[1:]) if a != "#" and b != "#"}


def nwords(text):
    return sum(1 for w in text.split() if re.search(r"[A-Za-z0-9]", w))


# ---------------------------------------------------------------- filters
BLOCK = """kill killed killing kills dead die died dies dying death deaths murder murdered murderer
suicide god gods jesus christ church religion religious muslim muslims islam christian christians jew jews
jewish bible pray prayed prayer sex sexual sexy gay lesbian drunk drug drugs cocaine heroin marijuana weed
war wars gun guns shoot shot shooting bomb bombs terrorist terrorists rape raped racist racism president
political politics politician politicians abortion stupid idiot idiots hate hates hated fat ugly damn hell
shit fuck fucking crap ass bitch naked cancer blood bloody weapon weapons prison jail nazi nazis slave slaves
corpse funeral grave coffin savage savages squaw nigger negro negroes indian indians chink jap japs
breed breeds whore prostitute virgin breast breasts pregnant divorce divorced cheated cheating stab stabbed
hang hanged hanging strangle strangled poison poisoned torture tortured execution executed victim victims
dumb moron retarded crazy insane cripple crippled deaf blind beggar beggars whip whipped beat beaten
smoke smoked smoking cigarette cigarettes tobacco opium whiskey whisky vodka beer wine alcohol alcoholic
kidnap kidnapped hostage robbed robbery thief thieves steal stole stolen crime criminal criminals
devil satan demon demons witch heaven sin sins holy priest pope allah soul souls
berber kabyle kabylie algeria algerian separatist separatists refugee refugees immigrant immigrants
fart poop pee toilet underwear bra panties horny lust virus pandemic vaccine vaccinated covid
police cop cops arrested arrest lawsuit sue sued abuse abused suicide depressed depression
kiss kissed kissing girlfriend boyfriend lover lovers
lied liar ghost ghosts vampire zombie hunt hunted hunting slaughter butcher wound wounded
dying cruel cruelty misery lash blow blows fight fought fighting enemy enemies battle
chinese eurasian portuguese hawaiian natives native cannibal yankee polynesian japanese italian loincloth
bosom prostration hysteria pneumonia typhoid carcass drowning suffocating knife rifle rifles salvation prophet
jerusalem divine prayers lord oligarchy revolution bourgeois kiddies plumb doggone gosh golly thee thou thy yea
soulless savagely tambo champagne lottery transgender ejaculation republicans republican democrats democrat
homophobic borders government hormone therapy decomposition gender queer trans capitalism capitalist communist
communism socialism socialist fascist fascism election elections vote voted protest protests army soldier
soldiers military mob leper lepers disease diseased sick sickness vomit vomited puke nauseating flesh strangling
hysterical whipped lashed cursed curse curses oath oaths lust nude rum gin liquor saloon gambling gamble
mistress slaver chinaman coolie coolies mexican mexicans negress heathen missionary missionaries tribe tribes
anarchist anarchists strikers strike scab scabs proletariat junta labor union unions wolf fangs
vegan trauma mental surgery fascists propaganda crisis espionage spirituality magic fired periods bleeding
lithium antibiotics infectious immigration race authoritarian ideology rights anxiety humanity destroy voices
conflict survive survival emergency disaster disasters climate warming economic national ecosystem sustainable
resilience unity dignity leadership collaboration cooperation creativity conservation boss manager cross
recovery biological gene chaos sheriff royal palace regret garbage constructed infected infection condition
conditions symptoms diagnosed disorder autism adhd medication pills pill dose patients patient hospital
nurse doctor doctors injury injured hurt pain painful bleed tumor diabetes allergy allergic
""".split()
BLOCK = set(BLOCK)


def blocked(text):
    return any(w in BLOCK for w in tokens(text))


STOP = set("a an the of to in on at is are was were be been am i you he she it we they my your his her its our their "
           "and or but that this for with as do does did not have has had will would can could me him them us".split())


def content_set(text):
    return {w for w in tokens(text) if w not in STOP}


def norm(text):
    return " ".join(tokens(text))


def near_dup(a, b):
    na, nb = norm(a), norm(b)
    if na == nb:
        return True
    if len(na) > 12 and len(nb) > 12 and (na in nb or nb in na):
        return True
    ca, cb = content_set(a), content_set(b)
    if len(ca) >= 3 and len(cb) >= 3:
        j = len(ca & cb) / len(ca | cb)
        if j >= 0.5:
            return True
    # same word bag ignoring stop words for short sentences
    if ca and ca == cb:
        return True
    return False


# ---------------------------------------------------------------- loaders
def load_arctic():
    out = []
    for line in open(f"{DL}/arctic/cmuarctic.data", encoding="latin-1"):
        m = re.match(r'\(\s*(arctic_[ab]\d+)\s+"(.*)"\s*\)', line.strip())
        if m:
            out.append((m.group(1), m.group(2).strip()))
    return out


def load_harvard():
    h = open(f"{DL}/harvard/harvard.html", encoding="utf-8", errors="replace").read()
    out = []
    parts = re.split(r"<h2>\s*List\s+(\d+)\s*</h2>", h)
    for i in range(1, len(parts), 2):
        ln = int(parts[i])
        items = re.findall(r"<li>(.*?)</li>", parts[i + 1], flags=re.S)
        for k, it in enumerate(items, 1):
            t = html.unescape(re.sub(r"<[^>]+>", "", it))
            t = re.sub(r"\s+", " ", t).strip()
            out.append((f"H{ln:02d}-{k:02d}", t))
    return out


def load_tatoeba():
    out = []
    for line in open(f"{DL}/tatoeba/eng_sentences_CC0.tsv", encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3 and p[1] == "eng":
            out.append((p[0], p[2].strip()))
    return out


DF = collections.Counter()
for _i, _t in load_tatoeba():
    DF.update(set(tokens(_t)))


def common_frac(text, thr):
    ws = tokens(text)
    return sum(1 for w in ws if DF[w] >= thr) / max(1, len(ws))


# ---------------------------------------------------------------- selection
def greedy(cands, budget_words, cnt, chosen_texts, exp=0.8, picker=None, max_n=None, rar=1.0):
    """cands: list of dict(id,text,di,n). Greedy pick by rarity-weighted diphone gain."""
    pool = list(cands)
    picked, words = [], 0
    first2 = collections.Counter()
    while pool and words < budget_words:
        allowed = picker(picked) if picker else None
        best, bg = None, -1
        for c in pool:
            if allowed and not allowed(c):
                continue
            if words + c["n"] > budget_words + 6:
                continue
            g = sum(1.0 / (1 + cnt[d]) ** rar for d in c["di"]) / (c["n"] ** exp) * c.get("w", 1.0)
            if g > bg:
                best, bg = c, g
        if best is None:
            if allowed:
                # relax: pick anything
                picker_backup = picker
                picker = None
                continue
            break
        pool.remove(best)
        f2 = " ".join(tokens(best["text"])[:2])
        if first2[f2] >= 3 or any(near_dup(best["text"], t) for t in chosen_texts):
            continue
        first2[f2] += 1
        picked.append(best)
        chosen_texts.append(best["text"])
        words += best["n"]
        for d in best["di"]:
            cnt[d] += 1
        if max_n and len(picked) >= max_n:
            break
    return picked


def prep(items, require_all_known=True):
    out = []
    for sid, text in items:
        if sid in REJ or blocked(text):
            continue
        seq, oov = phones(text)
        if require_all_known and oov:
            continue
        out.append({"id": sid, "text": text, "di": diphones(seq), "n": nwords(text)})
    return out


random.seed(20261223)
result = {}

# ---- ARCTIC
arc = load_arctic()
ARC_CAPS = set("I I'm I'll I've I'd Philip Phil Tom Joan Bill Jack Ruth Ernest Charles Martin Billy John Bob "
               "George Mr Mrs Miss Captain Christmas English American New York London Europe Joe Dick Johnny Harry "
               "Mary Dan Jerry Michael Frank Fred Smith Brown Monday Tuesday Wednesday Thursday Friday Saturday "
               "Sunday January February March April May June July August September October November December "
               "California San Francisco Pacific Atlantic America England".split())
QSTART = set("what how why where who do does did can could will would is are was were has have won't shall "
             "wonder don't didn't isn't aren't".split())


def arc_ok(text):
    ws = text.split()
    if "-" in text or ";" in text:
        return False
    for w in ws[1:]:
        core = w.strip(",.?!")
        if core[:1].isupper() and core.split("'")[0] not in ARC_CAPS:
            return False
    if tokens(text)[0] in QSTART:
        return False
    return True


arc_c = [c for c in prep(arc) if 5 <= c["n"] <= 16 and not re.search(r"\d", c["text"]) and arc_ok(c["text"])]
for c in arc_c:
    c["w"] = 0.3 + common_frac(c["text"], 3) ** 3
print("arctic total", len(arc), "candidates", len(arc_c))
all_train_texts = []
cnt = collections.Counter()
tr = greedy(arc_c, 2800, cnt, all_train_texts)
ids = {c["id"] for c in tr}
result["arctic"] = {"train": tr}
arc_ids = ids

# ---- HARVARD
hv = load_harvard()
hv_c = prep(hv)
print("harvard total", len(hv), "candidates", len(hv_c))
cnt = collections.Counter()
tr = greedy(hv_c, 1400, cnt, all_train_texts)
ids = {c["id"] for c in tr}
result["harvard"] = {"train": tr}
hv_ids = ids

# ---- TATOEBA
ALLOWED_CAPS = set("I I'm I'll I've I'd Tom Mary Monday Tuesday Wednesday Thursday Friday Saturday Sunday January "
                   "February March April May June July August September October November December English "
                   "Christmas".split())
IMPER = set("please don't let's let come go take give tell show look listen stop wait keep be try put turn open "
            "close call ask bring get make help never remember stay sit stand hold have leave read write say speak "
            "watch use check pick send follow enjoy feel hurry think imagine forget pass meet wake find start eat "
            "drink buy pay move run walk drive relax calm".split())


PERS = set("i i'm i'll i've i'd you you're you'll you've you'd we we're we'll we've my your our me us let's "
           "mine yours".split())


def tat_ok(text):
    if not re.fullmatch(r"[A-Z][A-Za-z ,.'?!-]*[.?!]", text):
        return False
    if text.count(".") + text.count("?") + text.count("!") > 2 or ".." in text:
        return False
    ws = text.split()
    for w in ws[1:]:
        core = w.strip(",.?!")
        if core[:1].isupper() and core not in ALLOWED_CAPS and core.split("'")[0] not in ALLOWED_CAPS:
            return False
    return True


def tat_type(text):
    if text.endswith("?"):
        return "question"
    if text.endswith("!"):
        return "exclamation"
    if tokens(text)[0] in IMPER or text.lower().startswith(("don't", "let's")):
        return "command"
    return "statement"


def bucket(n):
    return "short" if n <= 5 else ("medium" if n <= 9 else "long")


tat = load_tatoeba()
tat_c = []
seen = set()
for c in prep([(i, t) for i, t in tat if tat_ok(t)]):
    if not 3 <= c["n"] <= 14 or common_frac(c["text"], 30) < 1.0:
        continue
    if 12759000 <= int(c["id"]) <= 12779999:
        continue
    if not (set(tokens(c["text"])) & PERS) and not c["text"].endswith(("?", "!")) \
            and tokens(c["text"])[0] not in IMPER:
        continue
    k = norm(c["text"])
    if k in seen:
        continue
    seen.add(k)
    c["type"] = tat_type(c["text"])
    c["bucket"] = bucket(c["n"])
    c["tm"] = bool(re.search(r"\b(Tom|Mary)\b", c["text"]))
    tat_c.append(c)
print("tatoeba total", len(tat), "candidates", len(tat_c), collections.Counter(c["type"] for c in tat_c))

TYPE_T = {"question": 0.26, "exclamation": 0.08, "command": 0.11, "statement": 0.55}
BUCK_T = {"short": 0.32, "medium": 0.45, "long": 0.23}


def make_picker():
    def picker(picked):
        n = len(picked) + 1
        tc = collections.Counter(c["type"] for c in picked)
        bc = collections.Counter(c["bucket"] for c in picked)
        tmc = sum(c["tm"] for c in picked)
        t = max(TYPE_T, key=lambda k: TYPE_T[k] * n - tc[k])
        b = max(BUCK_T, key=lambda k: BUCK_T[k] * n - bc[k])
        tm_ok = tmc < 0.06 * n
        return lambda c: c["type"] == t and c["bucket"] == b and (tm_ok or not c["tm"])
    return picker


cnt = collections.Counter()
tr = greedy(tat_c, TAT_TRAIN, cnt, all_train_texts, exp=0.0, picker=make_picker(), rar=0.5)
ids = {c["id"] for c in tr}
result["tatoeba"] = {"train": tr}
ev_texts = list(all_train_texts)
result["arctic"]["eval"] = greedy([c for c in arc_c if c["id"] not in arc_ids], 400, collections.Counter(), ev_texts)
result["harvard"]["eval"] = greedy([c for c in hv_c if c["id"] not in hv_ids], 270, collections.Counter(), ev_texts)
result["tatoeba"]["eval"] = greedy([c for c in tat_c if c["id"] not in ids], TAT_EVAL, collections.Counter(),
                                   ev_texts, exp=0.0, rar=0.5, picker=make_picker())

for src, d in result.items():
    for split, lst in d.items():
        print(src, split, len(lst), sum(c["n"] for c in lst))
        for c in lst:
            c.pop("di")

json.dump(result, open(OUT, "w"), indent=1)
