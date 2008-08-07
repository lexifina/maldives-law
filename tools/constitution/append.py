"""Add the three Schedules of the Constitution of the Republic of Maldives to constitution/.

Run from the repository root (Python 3.10+; reading the PDFs needs the `pypdfium2` package, everything else is
standard library):

    python -X utf8 tools/constitution/append.py --src DIR            # fetch, write, check
    python -X utf8 tools/constitution/append.py --src DIR --commit   # ... and commit

What it does:

1. Reads the in-force consolidation page of the Constitution on mvlaw.gov.mv (CONSOLIDATION) and takes the PDF that
   the page attaches to each Schedule (ޖަދުވަލު 1, 2, 3; the page itself carries no text for them), saving the
   PDFs to DIR.
2. Takes each PDF's text layer in logical order and undoes the right-to-left artefacts of the layer: a vowel sign
   printed after the full stop, comma, hyphen or slash it belongs before ("ވ.ެ" -> "ވެ."), mirrored brackets,
   ".1" item numbers ("1."), and lines whose left-to-right run came out reversed (".ެވެއ T 818 A" -> "A 818 T
   އެވެ.").
3. Writes constitution/schedule-1.md (oaths of office), schedule-2.md (administrative divisions) and schedule-3.md
   (national flag; the drawing of the flag is not reproduced), each `# ޖަދުވަލު N` followed by the text.
4. Checks every file against its PDF: the letters and digits of the file, in order, equal those of the PDF's text
   layer (whitespace and punctuation aside; the reversed runs compared after reversal), and prints "N/N match".
5. --commit: one commit, authored by the Constitution (2008) and dated noon on 7 August 2008 (Maldives time): the
   Schedules' wording is the same in the 2008 Government Gazette text of the Constitution and in every
   consolidation that attaches them (758 to 1304); committer Lexifina, dated now, never earlier than HEAD's.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

CONSOLIDATION = 'https://mvlaw.gov.mv/en/legislations/6/consolidations/1304'
GAZETTE_2008 = 'https://mvlaw.gov.mv/storage/uploads/4nX3OelO/wieoei9x.pdf'
MARKS = 'ަ-ް'
NAMES = {1: 'oaths of office', 2: 'administrative divisions', 3: 'national flag'}


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (lexifina constitution tools)'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def schedule_links(page):
    props = json.loads(html.unescape(re.search(r'data-page="([^"]+)"', page).group(1)))['props']
    out = {}
    for s in props['sections']:
        m = re.match(r'ޖަދުވަލު (\d)$', (s.get('number') or '').strip())
        if m and s.get('embed_link'):
            out[int(m.group(1))] = s['embed_link']
    return out


def layer(pdf):
    import pypdfium2 as pdfium
    d = pdfium.PdfDocument(pdf)
    return '\n'.join(d[i].get_textpage().get_text_range() for i in range(len(d)))


def reversed_run(line):
    return bool(re.match(r'^\.[%s]' % MARKS, line))


def fix(line):
    line = re.sub(r'\s+', ' ', line).strip()
    if reversed_run(line):   # ".ެވެއ T 818 A": tokens in reverse order, Thaana tokens reversed
        toks = line.split(' ')[::-1]
        line = ' '.join(t[::-1] if re.search('[ހ-޿]', t) else t for t in toks)
    line = re.sub(r'([.،/])([%s]+)' % MARKS, r'\2\1', line)
    line = re.sub(r'-([%s]+)' % MARKS, r'\1-', line)
    line = line.translate(str.maketrans('()', ')('))
    line = re.sub(r'^\.(\d+) ', r'\1. ', line)
    line = re.sub(r' +', ' ', line).replace(' ،', '،').strip()
    return line


def build(k, raw):
    lines = [fix(x) for x in raw.splitlines() if x.strip()]
    out = ['# ޖަދުވަލު %d' % k]
    if k == 1:   # title, then per oath: its numbered heading and the oath as one paragraph
        out += ['', lines[0]]
        para = []
        for x in lines[1:]:
            if re.match(r'^\d+\. ', x):
                if para:
                    out += ['', ' '.join(para)]
                out += ['', x]
                para = []
            else:
                para.append(x)
        out += ['', ' '.join(para)]
    elif k == 2:  # title, then one line per division (code, name)
        out += ['', lines[0], '']
        out += [x + '  ' if i < len(lines) - 2 else x for i, x in enumerate(lines[1:])]
    else:         # title, the flag (drawing), then the three headed parts
        heads = ['ޤައުމީ ދިދަ އެކުލެވިގެންވާ ގޮތް', 'މިންތައް', 'ކުލަތައް']
        body = ' '.join(lines[2:])
        body = body.replace('ޤައުމީ ދިދަ އެކުލެވިގެންވާ ގޮތް ', '\x000').replace('މިންތައް ', '\x001', 1)
        body = body.replace('ކުލަތައް ', '\x002', 1)
        parts = body.split('\x00')
        assert parts[0] == '' and len(parts) == 4, parts[:1]
        out += ['', lines[0], '', '## ' + lines[1], '', '[figure: the national flag]']
        for p in parts[1:]:
            h = heads[int(p[0])]
            txt = p[1:].strip()
            if h == 'ކުލަތައް':   # one paragraph per colour
                txt = re.sub(r' (?=(?:ރަތްކުލަ|ހުދުކުލަ)-)', '\n\n', txt)
            out += ['', '## ' + h, '', txt]
    return '\n'.join(out) + '\n'


def skel(t):
    keep = lambda ch: ('ހ' <= ch <= 'ޥ') or ('ء' <= ch <= 'ي') or ch.isdigit() or ch.isascii() and ch.isalpha()
    return ''.join(ch for ch in t if keep(ch))


def check(k, raw, text):
    src = []
    for x in raw.splitlines():
        y = re.sub(r'\s+', ' ', x).strip()
        if reversed_run(y):
            toks = y.split(' ')[::-1]
            y = ' '.join(t[::-1] if re.search('[ހ-޿]', t) else t for t in toks)
        src.append(y)
    a = skel(''.join(src))
    own = re.sub(r'^# ޖަދުވަލު \d\n|^## |\[figure: the national flag\]', '', text, flags=re.M)
    b = skel(own)
    marks_a = sorted(re.findall('[%s]' % MARKS, raw))
    marks_b = sorted(re.findall('[%s]' % MARKS, own))
    return a == b and marks_a == marks_b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    src = Path(a.src)
    src.mkdir(parents=True, exist_ok=True)
    page_f = src / 'cons-1304.html'
    if not page_f.exists():
        page_f.write_bytes(get(CONSOLIDATION))
    links = schedule_links(page_f.read_text(encoding='utf-8'))
    assert sorted(links) == [1, 2, 3], links
    ok, sums, files = 0, {}, []
    for k in (1, 2, 3):
        f = src / ('schedule-%d.pdf' % k)
        if not f.exists():
            f.write_bytes(get(links[k]))
        sums[k] = hashlib.sha256(f.read_bytes()).hexdigest()
        raw = layer(str(f))
        text = build(k, raw)
        out = Path('constitution') / ('schedule-%d.md' % k)
        out.write_text(text, encoding='utf-8', newline='\n')
        files.append(str(out).replace(os.sep, '/'))
        ok += check(k, raw, text)
    print('%d/3 match' % ok)
    if ok != 3:
        sys.exit('mismatch')
    if not a.commit:
        return
    head_cd = int(subprocess.check_output(['git', 'log', '-1', '--format=%ct'], text=True).strip())
    now = max(int(dt.datetime.now(dt.timezone.utc).timestamp()), head_cd)
    msg = ('Constitution: Schedules 1-3 (oaths of office, administrative divisions, national flag)\n\n'
           'The three Schedules (ޖަދުވަލު) the Constitution refers to (Art. 12 flag, Art. 71 administrative\n'
           'divisions, the oaths of office), from the PDFs the official consolidation on mvlaw.gov.mv attaches to\n'
           'them; every file checked against its PDF (3/3 match). Their wording is the same in the 2008\n'
           'Government Gazette text and in every consolidation that attaches them, so they are dated with the\n'
           'Constitution. The drawing of the flag in Schedule 3 is not reproduced.\n\n'
           'In-force: 2008-08-07\n'
           'In-force-basis: Constitution of 2008; Schedules unchanged since (2008 Gazette text and consolidations 758-1304 compared)\n'
           'Source: %s\n' % CONSOLIDATION +
           ''.join('Source-schedule-%d: %s (sha256 %s)\n' % (k, links[k], sums[k]) for k in (1, 2, 3)) +
           'Kind: constitution\n')
    env = dict(os.environ, GIT_AUTHOR_NAME='Constitution of the Republic of Maldives (2008)',
               GIT_AUTHOR_EMAIL='constitution-2008@mvlaw-gov-mv.invalid', GIT_AUTHOR_DATE='2008-08-07T12:00:00+05:00',
               GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL='maldives-law@lexifina.com',
               GIT_COMMITTER_DATE='@%d +0000' % now)
    subprocess.run(['git', 'add', *files, 'tools/constitution/append.py'], check=True)
    subprocess.run(['git', '-c', 'user.name=Lexifina', '-c', 'user.email=maldives-law@lexifina.com',
                    '-c', 'core.autocrlf=false', 'commit', '-q', '-F', '-'], input=msg, text=True, env=env, check=True)
    print(subprocess.check_output(['git', 'log', '-1', '--format=%H %an|%ad|%cd'], text=True).strip())


if __name__ == '__main__':
    main()
