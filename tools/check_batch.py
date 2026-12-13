"""Check one or all translated batches against source/batches/:

    python tools/check_batch.py b007
    python tools/check_batch.py --all
"""
import glob, json, os, re, sys
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = re.compile(r'\[[^\]]*\]')
PH = re.compile(r'%[sd1-9]|µ')


def check_one(b):
    src_path = os.path.join(HERE, 'source', 'batches', b + '.jsonl')
    if not os.path.exists(src_path):
        print(f'[오류] {src_path}가 없습니다. 먼저 python tools/extract.py 를 실행하세요.')
        return 1
    src = [json.loads(l) for l in open(src_path, encoding='utf-8')]
    tr = {}
    bad_json = 0
    for p in sorted(glob.glob(os.path.join(HERE, 'translation', b + '_*.jsonl'))):
        for n, line in enumerate(open(p, encoding='utf-8'), 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError as e:
                print(f'BAD JSON {os.path.basename(p)}:{n}: {e}')
                bad_json += 1
                continue
            tr[r['k']] = r['ko']

    missing = [s for s in src if s['k'] not in tr]
    bad_tags = [s for s in src if s['k'] in tr and TAG.findall(tr[s['k']]) != TAG.findall(s['en'])]
    bad_ph = [s for s in src if s['k'] in tr and Counter(PH.findall(TAG.sub('', tr[s['k']]))) != Counter(PH.findall(TAG.sub('', s['en'])))]
    newline = [s for s in src if s['k'] in tr and ('\n' in tr[s['k']] or '\r' in tr[s['k']])]
    print(f'{b}: {len(src)} lines, {len(tr)} translated, {len(missing)} missing, '
          f'{len(bad_tags)} tag mismatches, {len(bad_ph)} placeholder mismatches, {len(newline)} with newlines')
    for s in missing[:20]:
        print('  MISSING', s['k'], s['id'])
    for s in bad_tags[:20]:
        print('  TAGS', s['k'], s['id'], '| en:', TAG.findall(s['en']), '| ko:', TAG.findall(tr[s['k']]))
    for s in bad_ph[:20]:
        print('  PH', s['k'], s['id'], '| en:', PH.findall(s['en']), '| ko:', PH.findall(tr[s['k']]))
    for s in newline[:20]:
        print('  NEWLINE', s['k'], s['id'])
    return bad_json + len(missing) + len(bad_tags) + len(bad_ph) + len(newline)


def main():
    args = sys.argv[1:]
    if not args or '--all' in args:
        batches = [os.path.basename(p)[:-6] for p in sorted(glob.glob(os.path.join(HERE, 'source', 'batches', 'b*.jsonl')))]
        if not batches:
            print('[오류] source/batches/가 없습니다. 먼저 python tools/extract.py 를 실행하세요.')
            sys.exit(1)
    else:
        batches = args
    errors = sum(check_one(b) for b in batches)
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
