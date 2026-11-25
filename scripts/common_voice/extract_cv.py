'''Count canonical and realized word pronunciations in CV MAUS TextGrids.

Reads textgrids/<stem>.TextGrid for every stem in clip_stems.txt (no
directory listing; NFS listing is slow) and writes aggregate counts:
  kas: "word<TAB>KAS-MAU syllabified canonical" -> tokens
  mau: "word<TAB>MAU realized phones"           -> tokens
Usage: python3 extract_cv.py <language root> <iso> <output json> [workers]
'''
import json
import re
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

INTERVAL = re.compile(r'xmin = ([\d.]+)\s*\n\s*xmax = ([\d.]+)\s*\n\s*'
    r'text = "((?:[^"]|"")*)"')
ROOT = None


def tiers(text):
    '''Return {tier name: [(xmin, xmax, text), ...]}.'''
    out = {}
    for part in text.split('item [')[2:]:
        name = re.search(r'name = "([^"]*)"', part)
        if name:
            out[name.group(1)] = [(float(a), float(b), t.replace('""', '"'))
                for a, b, t in INTERVAL.findall(part)]
    return out


def clip_counts(stem):
    kas, mau, errors = Counter(), Counter(), Counter()
    try:
        path = ROOT / 'textgrids' / f'{stem}.TextGrid'
        found = tiers(path.read_text(encoding='utf-8', errors='replace'))
    except OSError:
        errors['unreadable'] += 1
        return kas, mau, errors
    words = found.get('ORT-MAU', [])
    syllabified = found.get('KAS-MAU', [])
    segments = found.get('MAU', [])
    if len(words) != len(syllabified):
        errors['ort_kas_mismatch'] += 1
        return kas, mau, errors
    for (start, end, word), (_, _, canon) in zip(words, syllabified):
        word = word.strip().lower()
        if not word or not canon.strip():
            continue
        kas[f'{word}\t{canon.strip()}'] += 1
        phones = [t for a, b, t in segments if a >= start - 1e-6
            and b <= end + 1e-6 and t and not t.startswith('<')]
        if phones:
            mau[f'{word}\t{" ".join(phones)}'] += 1
    return kas, mau, errors


def init(root):
    global ROOT
    ROOT = Path(root)


def main():
    root, iso, output = sys.argv[1:4]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 32
    stems = Path(root, 'clip_stems.txt').read_text().split()
    kas, mau, errors = Counter(), Counter(), Counter()
    with Pool(workers, initializer=init, initargs=(root,)) as pool:
        for i, (k, m, e) in enumerate(pool.imap_unordered(
                clip_counts, stems, chunksize=200)):
            kas.update(k)
            mau.update(m)
            errors.update(e)
            if i % 50000 == 0:
                print(iso, i, len(stems), flush=True)
    Path(output).write_text(json.dumps({'iso': iso, 'clips': len(stems),
        'errors': errors, 'kas': kas, 'mau': mau}, ensure_ascii=False))
    print(iso, 'done', len(kas), 'kas types', dict(errors), flush=True)


if __name__ == '__main__':
    main()
