import json, hashlib, re

words = json.load(open("__JSON_FILE__", encoding="utf-8"))
assert len(words) >= 60  # word list is NOT capped at a fixed count (2026-11 확정 규칙); quiz still draws the first 60

# quiz uses the first 60 words (order of appearance); any extra words beyond that are
# vocabulary-list-only (not quizzed), per the "no fixed count" rule
selected = words[:60]

def normalize(s):
    s = s.strip().lower()
    s = re.sub(r"[\s,./·\-()]", "", s)
    return s

def sha256_hex(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

LABELS = {'동사','문맥상','형용사','과거형','환경 문제 등','연대 앞에 사용','복수형','명사'}
ENDINGS = (('하다',['','한','함','하는']),('적인',['적']),('되다',['된','됨']),('된',['되다']),
           ('한',['하다']),('하는',['하다']),('했다',['하다']),('스러운',['스럽다']),
           ('스럽다',['스러운']),('적으로',['적']))

def variants(kdef, ensyn):
    """Accepted answers: each comma item, the same without (notes) and ~particles,
    and common Korean endings."""
    base = [p for p in re.split(r'[,;]', kdef) + ensyn.split(',')]
    for s in (kdef, ensyn):
        base += re.split(r'[,;]', re.sub(r'\([^()]*\)', '', s))
    base += [x for x in re.findall(r'\(([^()]*)\)', kdef) if x not in LABELS and re.search('[가-힣]', x)]
    parts = []
    for v in (b.strip() for b in base):
        if not v:
            continue
        cands = [v, re.sub(r'^~(에게|에|와|과|을|를|의|으로|로|이|가|에서)?\s*', '', v)]
        for c in list(cands):
            if re.search('[가-힣]', c):
                for suf, reps in ENDINGS:
                    if c.endswith(suf) and len(c) - len(suf) >= 2:
                        cands += [c[:-len(suf)] + r for r in reps]
                        break
        parts += [c for c in cands if normalize(c)]
    return list(dict.fromkeys(parts))

quiz_a = []
quiz_b = []
for i, w in enumerate(selected):
    assert w['kdef'].strip() and w['ensyn'].strip(), f"뜻 또는 동의어 누락: {w['word']}"
    display = f"{w['kdef']}  ({w['ensyn']})"
    vs = variants(w['kdef'], w['ensyn'])
    hashes = list(dict.fromkeys(sha256_hex(normalize(v)) for v in vs))
    item = {"id": 0, "word": w["word"], "hashes": hashes, "display": display}
    if i % 2 == 0:
        quiz_a.append(item)
    else:
        quiz_b.append(item)

for i, item in enumerate(quiz_a, 1):
    item["id"] = i
for i, item in enumerate(quiz_b, 1):
    item["id"] = i

print("A:", len(quiz_a), "B:", len(quiz_b))

json.dump(quiz_a, open("quiz_a_data.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(quiz_b, open("quiz_b_data.json", "w", encoding="utf-8"), ensure_ascii=False)
print("wrote quiz_a_data.json, quiz_b_data.json")
