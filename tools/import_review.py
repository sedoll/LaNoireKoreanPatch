"""Import edited translations from CSV, JSONL, or JSON back into translation/*.jsonl.

Accepts:
- CSV exported by export_review.py: uses `new_ko` if non-empty, otherwise compares `ko` against current translation.
- JSONL: lines of {"k": "...", "ko": "..."} (or "new_ko").
- JSON: either {"k": "ko", ...} or {"fixes": [{"k": "...", "ko": "..."}, ...]}.

Validates [tags] (exact set & order), %s/%d/µ placeholders, and newlines before writing.

Examples:
    python tools/import_review.py work/case_pt006.csv --dry-run
    python tools/import_review.py work/case_pt006.csv
    python tools/import_review.py work/fixes.json
"""
import argparse, csv, glob, json, os, re, sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = re.compile(r'\[[^\]]*\]')
PH = re.compile(r'%[sd1-9]|µ')


def load_repo():
    tr, tf = {}, {}
    for fp in sorted(glob.glob(os.path.join(HERE, 'translation', 'b*.jsonl'))):
        bn = os.path.basename(fp)
        for line in open(fp, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                tr[r['k']] = r['ko']
                tf[r['k']] = bn
    src = {}
    for bp in sorted(glob.glob(os.path.join(HERE, 'source', 'batches', 'b*.jsonl'))):
        for line in open(bp, encoding='utf-8'):
            r = json.loads(line)
            src[r['k']] = r
    return tr, tf, src


def parse_input(path):
    ext = os.path.splitext(path)[1].lower()
    updates = {}
    if ext == '.csv':
        with open(path, encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                k = (row.get('k') or '').strip()
                if not k:
                    continue
                val = (row.get('new_ko') or '').strip() or (row.get('ko') or '')
                if val:
                    updates[k] = val
    elif ext == '.jsonl':
        for ln, line in enumerate(open(path, encoding='utf-8-sig'), 1):
            if not line.strip():
                continue
            r = json.loads(line)
            k = r.get('k')
            val = r.get('new_ko') or r.get('ko')
            if k and isinstance(val, str) and val.strip():
                updates[k] = val
    elif ext == '.json':
        data = json.load(open(path, encoding='utf-8-sig'))
        if isinstance(data, dict) and 'fixes' in data and isinstance(data['fixes'], list):
            for item in data['fixes']:
                if isinstance(item, dict) and 'k' in item and ('ko' in item or 'new_ko' in item):
                    updates[item['k']] = str(item.get('new_ko') or item.get('ko'))
        elif isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, str):
                    updates[k] = v
        else:
            raise ValueError('지원하지 않는 JSON 구조입니다.')
    else:
        raise ValueError(f'지원하지 않는 파일 확장자입니다: {ext} (.csv, .jsonl, .json 지원)')
    return updates


def main():
    ap = argparse.ArgumentParser(description='수정한 CSV/JSONL/JSON 번역을 검증 후 translation/*.jsonl에 반영합니다.')
    ap.add_argument('input', help='가져올 파일 경로 (.csv, .jsonl, .json)')
    ap.add_argument('--dry-run', action='store_true', help='실제로 저장하지 않고 변경 내역과 오류만 미리 보기')
    args = ap.parse_args()

    tr, tf, src = load_repo()
    updates = parse_input(args.input)

    valid_changes = {}
    errors = []
    for k, new_ko in updates.items():
        if k not in tr:
            errors.append(f'알 수 없는 키: {k}')
            continue
        if new_ko == tr[k]:
            continue
        if not new_ko.strip() or '\n' in new_ko or '\r' in new_ko:
            errors.append(f'빈 문장 또는 줄바꿈 포함: {k}')
            continue
        if k in src:
            en = src[k]['en']
            if TAG.findall(new_ko) != TAG.findall(en):
                errors.append(f'태그 불일치 ({k}, {src[k]["id"]}): en={TAG.findall(en)} ko={TAG.findall(new_ko)}')
                continue
            if Counter(PH.findall(TAG.sub('', new_ko))) != Counter(PH.findall(TAG.sub('', en))):
                errors.append(f'플레이스홀더 불일치 ({k}, {src[k]["id"]})')
                continue
        valid_changes[k] = new_ko

    print(f'입력 {len(updates)}건 중 실제 변경 {len(valid_changes)}건, 검증 실패 {len(errors)}건')
    for e in errors[:20]:
        print('  [오류]', e)
    if errors:
        print('검증 오류가 있어 저장을 중단했습니다. 위 오류를 고친 뒤 다시 실행하세요.')
        sys.exit(1)

    if not valid_changes:
        print('변경된 문장이 없습니다.')
        return

    if args.dry_run:
        for k, new_ko in list(valid_changes.items())[:30]:
            sid = src[k]['id'] if k in src else k
            print(f'  [{tf[k]}] {sid}')
            print(f'    OLD: {tr[k]}')
            print(f'    NEW: {new_ko}')
        if len(valid_changes) > 30:
            print(f'  ... 외 {len(valid_changes) - 30}건')
        return

    by_file = defaultdict(dict)
    for k, new_ko in valid_changes.items():
        by_file[tf[k]][k] = new_ko

    for bn, fdict in sorted(by_file.items()):
        fp = os.path.join(HERE, 'translation', bn)
        rows = [json.loads(l) for l in open(fp, encoding='utf-8') if l.strip()]
        for r in rows:
            if r['k'] in fdict:
                r['ko'] = fdict[r['k']]
        tmp = fp + '.tmp'
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        os.replace(tmp, fp)
        print(f'  반영 완료: {bn} ({len(fdict)}줄)')
    print(f'총 {len(valid_changes)}줄을 {len(by_file)}개 파일에 반영했습니다.')


if __name__ == '__main__':
    main()
