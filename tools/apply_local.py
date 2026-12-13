"""Build translation.json from translation/*.jsonl (stdlib only) for quick local testing.

Because font rendering requires Pillow + numpy + NotoSansKR-VF.ttf, contributors who only edit
translations can export a drop-in `translation.json` (or directly update an existing extracted
`LANoire_KoreanPatch_vX.X` folder and re-apply it to the game) using Python's standard library alone.

Examples:
    python tools/apply_local.py                                            # -> dist/translation.json
    python tools/apply_local.py --patch-dir "C:/.../LANoire_KoreanPatch_v1.1"
    python tools/apply_local.py --patch-dir "C:/.../LANoire_KoreanPatch_v1.1" --install
"""
import argparse, glob, json, os, subprocess, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build_translation_json(out_path):
    tr = {}
    for p in sorted(glob.glob(os.path.join(HERE, 'translation', 'b*.jsonl'))):
        for line in open(p, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                tr[r['k']] = r['ko']
    by_id = json.load(open(os.path.join(HERE, 'translation', 'id_overrides.json'), encoding='utf-8'))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'strings': tr, 'by_id': by_id}, f, ensure_ascii=False, separators=(',', ':'))
    print(f'translation.json 생성 완료: {len(tr)}줄 + id 오버라이드 {len(by_id)}개 -> {out_path}')
    return out_path


def main():
    ap = argparse.ArgumentParser(description='수정한 번역을 translation.json으로 묶거나 기존 패치 폴더에 바로 적용합니다.')
    ap.add_argument('--out', default=os.path.join(HERE, 'dist', 'translation.json'),
                    help='translation.json 출력 경로 (기본: dist/translation.json)')
    ap.add_argument('--patch-dir', help='압축을 푼 배포 패치 폴더 (data/translation.json을 자동 갱신)')
    ap.add_argument('--install', action='store_true', help='--patch-dir과 함께 사용 시 즉시 게임에 패치 재적용')
    ap.add_argument('--game', help='--install 시 게임 폴더 수동 지정')
    args = ap.parse_args()

    if args.patch_dir:
        patch_dir = os.path.abspath(args.patch_dir)
        target = os.path.join(patch_dir, 'data', 'translation.json')
        if not os.path.isdir(os.path.join(patch_dir, 'data')):
            print(f'[오류] 올바른 패치 폴더가 아닙니다 (data 폴더 없음): {patch_dir}', file=sys.stderr)
            sys.exit(1)
        build_translation_json(target)
        if args.install:
            patcher_py = os.path.join(patch_dir, 'patcher', 'patcher.py')
            cmd = [sys.executable, patcher_py, 'install']
            if args.game:
                cmd.append(args.game)
            sys.exit(subprocess.call(cmd))
        else:
            print(f'이제 "{patch_dir}" 안의 한글패치_설치.bat 을 실행하면 수정한 번역이 게임에 적용됩니다.')
    else:
        build_translation_json(args.out)
        print('이 파일을 기존 패치 폴더의 data/translation.json에 덮어쓴 뒤 한글패치_설치.bat 을 실행하세요.')


if __name__ == '__main__':
    main()
