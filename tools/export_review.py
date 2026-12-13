"""Export English source + current Korean translation side-by-side for proofreading.

Requires source/batches/ (run `python tools/extract.py` first).
Exports go to work/ (gitignored) so copyrighted game text is never committed by mistake.

Examples:
    python tools/export_review.py --list-cases
    python tools/export_review.py --case pt006                     # work/case_pt006.csv (Excel-ready)
    python tools/export_review.py --case pt006 --format jsonl      # work/case_pt006.jsonl (AI/LLM-ready)
    python tools/export_review.py --batch b024                     # work/batch_b024.csv
    python tools/export_review.py --speaker patrolmandunn --context 1
    python tools/export_review.py --search "칼루"
    python tools/export_review.py --all --format csv
"""
import argparse, csv, glob, json, os, re, sys
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASE_RE = re.compile(r'^([a-z]{2,3}\d+)_', re.I)


def load_all():
    batch_files = sorted(glob.glob(os.path.join(HERE, 'source', 'batches', 'b*.jsonl')))
    if not batch_files:
        print('[오류] source/batches/가 없습니다. 먼저 python tools/extract.py 를 실행하세요.', file=sys.stderr)
        sys.exit(1)

    tr, tf = {}, {}
    for fp in sorted(glob.glob(os.path.join(HERE, 'translation', 'b*.jsonl'))):
        bn = os.path.basename(fp)
        for line in open(fp, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                tr[r['k']] = r['ko']
                tf[r['k']] = bn

    rows = []
    for bp in batch_files:
        b = os.path.basename(bp)[:-6]
        for line in open(bp, encoding='utf-8'):
            s = json.loads(line)
            rows.append({
                'batch': b,
                'file': tf.get(s['k'], ''),
                'k': s['k'],
                'id': s['id'],
                'en': s['en'],
                'ko': tr.get(s['k'], ''),
            })
    return rows


def case_code(sid):
    m = CASE_RE.match(sid)
    if m:
        return m.group(1).lower()
    low = sid.lower()
    if low.startswith(('ui_', 'key_', 'tutorial_', 'notebook_', 'outfits_')):
        return 'ui'
    if low.startswith('global_'):
        return 'global'
    if low.startswith('clue_'):
        m2 = re.search(r'_([a-z]{2,3}\d+)_', low)
        return m2.group(1) if m2 else 'clue'
    return 'other'


def write_output(rows, out_path, fmt):
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    if fmt == 'csv':
        # UTF-8 with BOM so Excel on Windows opens Korean cleanly without garbling
        with open(out_path, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['batch', 'file', 'k', 'id', 'en', 'ko', 'new_ko'])
            for r in rows:
                w.writerow([r['batch'], r['file'], r['k'], r['id'], r['en'], r['ko'], ''])
    else:
        with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(f'{len(rows)}줄 내보내기 완료 -> {out_path}')


def main():
    ap = argparse.ArgumentParser(description='원문(영어)과 현재 한국어 번역을 나란히 내보냅니다 (work/ 폴더).')
    ap.add_argument('--list-cases', action='store_true', help='사건/카테고리 코드 목록과 줄 수 출력')
    ap.add_argument('--case', help='특정 사건/카테고리 코드 (예: pt006, at001, ah002, ui, global)')
    ap.add_argument('--batch', help='특정 배치 (예: b024)')
    ap.add_argument('--speaker', help='화자 토큰 필터 (예: patrolmandunn, phelps, galloway, kalou)')
    ap.add_argument('--search', help='영어 원문, 한국어 번역, 또는 id 검색어 (대소문자 무시)')
    ap.add_argument('--all', action='store_true', help='전체 22,104줄 내보내기')
    ap.add_argument('--context', type=int, default=0, help='필터 일치 항목 앞뒤로 포함할 문맥 줄 수 (기본 0)')
    ap.add_argument('--format', choices=('csv', 'jsonl'), default='csv', help='출력 형식 (기본: csv)')
    ap.add_argument('--out', help='출력 파일 경로 (기본값: work/<조건>.<형식>)')
    args = ap.parse_args()

    rows = load_all()

    if args.list_cases:
        cnt = Counter(case_code(r['id']) for r in rows)
        for code, n in sorted(cnt.items()):
            print(f'  {code:10s}: {n:5d}줄')
        return

    if not any([args.case, args.batch, args.speaker, args.search, args.all]):
        ap.print_help()
        sys.exit(1)

    matched_idx = set()
    for i, r in enumerate(rows):
        ok = True
        if args.case and case_code(r['id']) != args.case.lower():
            ok = False
        if args.batch and r['batch'].lower() != args.batch.lower():
            ok = False
        if args.speaker and f'_{args.speaker.lower()}_' not in r['id'].lower():
            ok = False
        if args.search:
            q = args.search.lower()
            if q not in r['en'].lower() and q not in r['ko'].lower() and q not in r['id'].lower():
                ok = False
        if ok:
            for j in range(max(0, i - args.context), min(len(rows), i + args.context + 1)):
                matched_idx.add(j)

    selected = [rows[i] for i in sorted(matched_idx)]
    if not selected:
        print('조건에 맞는 문장이 없습니다.')
        return

    if args.out:
        out_path = args.out
    else:
        parts = []
        if args.all: parts.append('all')
        if args.case: parts.append(f'case_{args.case.lower()}')
        if args.batch: parts.append(f'batch_{args.batch.lower()}')
        if args.speaker: parts.append(f'speaker_{args.speaker.lower()}')
        if args.search: parts.append('search_' + re.sub(r'[^\w가-힣-]+', '_', args.search)[:24])
        out_path = os.path.join(HERE, 'work', '_'.join(parts) + '.' + args.format)

    write_output(selected, out_path, args.format)


if __name__ == '__main__':
    main()
