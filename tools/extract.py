"""Extract every StringTableString (English/Japanese + IDs) from L.A. Noire.

Usage:
    python tools/extract.py                                 # auto-detect Steam path -> source/strings.jsonl + source/batches/
    python tools/extract.py --game "C:/.../L.A.Noire"       # specify game folder manually
    python tools/extract.py source/strings.jsonl --no-batches
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BIG_SOURCES, ROOT_ATB, game_paths, wad_read
import atbstr, bigpc, make_batches


def extract_strings(game_hint=None, out_path=None):
    game, pc, wad_path = game_paths(game_hint)
    if not out_path:
        out_path = os.path.join(HERE, 'source', 'strings.jsonl')
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    print(f'게임 폴더: {game}')

    rows = []

    def dump(src, blob):
        for i, r in enumerate(atbstr.records(blob)):
            en = atbstr.text(blob, r['fields']['en'])
            ja = atbstr.text(blob, r['fields']['ja'])
            rows.append(dict(src=src, n=i, id=r['id'], en=en, ja=ja))

    d, ents, names, _ = wad_read(wad_path)
    i = names.index(ROOT_ATB)
    dump('wad:' + ROOT_ATB, d[ents[i][1]:ents[i][1] + ents[i][2]])
    del d

    for bn in BIG_SOURCES:
        b = bigpc.Big(pc + bn)
        for e in b.entries:
            if b.read(e, first_only=True)[:4] != b'ATB\x04':
                continue
            dump(f'big:{bn}:{e.hash:08x}', b.read(e))
        b.f.close()

    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(f'{len(rows)} records, {len({r["en"] for r in rows})} unique english -> {out_path}')
    return out_path


def main():
    ap = argparse.ArgumentParser(description='게임 아카이브에서 영어/일본어 원문을 추출합니다.')
    ap.add_argument('out', nargs='?', default=os.path.join(HERE, 'source', 'strings.jsonl'),
                    help='출력 jsonl 경로 (기본값: source/strings.jsonl)')
    ap.add_argument('--game', help='L.A. Noire 설치 폴더 (생략 시 Steam 라이브러리에서 자동 탐지)')
    ap.add_argument('--no-batches', action='store_true', help='source/batches/*.jsonl 자동 분할 생략')
    args = ap.parse_args()
    try:
        out_path = extract_strings(args.game, args.out)
    except FileNotFoundError as e:
        print(f'[오류] {e}', file=sys.stderr)
        sys.exit(1)
    if not args.no_batches:
        make_batches.build_batches(out_path)


if __name__ == '__main__':
    main()
