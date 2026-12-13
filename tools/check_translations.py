"""Validate all translation/*.jsonl and translation/id_overrides.json.

Works in two modes:
- Always (CI / without game files): JSON syntax, key format, non-empty strings, no embedded newlines,
  balanced [brackets], no stray CJK/Cyrillic characters, valid id_overrides.json.
- With source/batches/ present: also checks 100% coverage, exact [tag] multiset & order match,
  and exact %s/%d/µ placeholder match against English source.
"""
import glob, json, os, re, sys
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = re.compile(r'\[[^\]]*\]')
PH = re.compile(r'%[sd1-9]|µ')
KEY_RE = re.compile(r'^[0-9a-f]{12}$')
CJK_RE = re.compile(r'[\u4e00-\u9fff\u3040-\u30ff]')
CYR_RE = re.compile(r'[\u0400-\u04ff]')


def unbalanced_brackets(text):
    if text.strip() in ('[', ']'):
        return False
    depth = 0
    for ch in text:
        if ch == '[':
            depth += 1
        elif ch == ']':
            depth -= 1
            if depth < 0:
                return True
    return depth != 0


def main():
    errors = []
    tr = {}
    tr_file = {}
    files = sorted(glob.glob(os.path.join(HERE, 'translation', 'b*.jsonl')))
    if not files:
        print('[오류] translation/b*.jsonl 파일을 찾지 못했습니다.')
        sys.exit(1)

    for fp in files:
        bn = os.path.basename(fp)
        seen_in_file = set()
        raw = open(fp, 'rb').read()
        try:
            text = raw.decode('utf-8')
        except UnicodeDecodeError as e:
            errors.append(f'{bn}: UTF-8 디코딩 오류 ({e})')
            continue

        for ln, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f'{bn}:{ln}: JSON 구문 오류 ({e})')
                continue
            if not isinstance(r, dict) or 'k' not in r or 'ko' not in r:
                errors.append(f'{bn}:{ln}: 필수 키(k, ko) 누락')
                continue
            k, ko = r['k'], r['ko']
            if not isinstance(k, str) or not KEY_RE.match(k):
                errors.append(f'{bn}:{ln}: 잘못된 k 형식 ({k!r})')
                continue
            if k in seen_in_file:
                errors.append(f'{bn}:{ln}: 파일 내 중복 k ({k})')
            seen_in_file.add(k)
            if not isinstance(ko, str) or not ko.strip():
                errors.append(f'{bn}:{ln}: 빈 번역문 ({k})')
                continue
            if '\n' in ko or '\r' in ko:
                errors.append(f'{bn}:{ln}: 번역문에 줄바꿈 문자 포함 ({k})')
            if unbalanced_brackets(ko):
                errors.append(f'{bn}:{ln}: 대괄호 짝 불일치 ({k}): {ko[:60]}')
            ko_nt = TAG.sub('', ko)
            if CJK_RE.search(ko_nt):
                errors.append(f'{bn}:{ln}: 한자/일본어 문자 혼입 ({k}): {ko[:60]}')
            if CYR_RE.search(ko_nt):
                errors.append(f'{bn}:{ln}: 키릴 문자 혼입 ({k}): {ko[:60]}')
            tr[k] = ko
            tr_file[k] = bn

    # Validate id_overrides.json
    ov_path = os.path.join(HERE, 'translation', 'id_overrides.json')
    try:
        ov = json.load(open(ov_path, encoding='utf-8'))
        if not isinstance(ov, dict):
            errors.append('id_overrides.json: JSON 객체가 아닙니다.')
        else:
            for k, v in ov.items():
                if not isinstance(v, str) or not v.strip() or '\n' in v:
                    errors.append(f'id_overrides.json: 잘못된 값 ({k})')
    except Exception as e:
        errors.append(f'id_overrides.json: 읽기 실패 ({e})')

    # If source/batches/ is available, run full source cross-check
    batch_files = sorted(glob.glob(os.path.join(HERE, 'source', 'batches', 'b*.jsonl')))
    src_checked = 0
    if batch_files:
        for bp in batch_files:
            b = os.path.basename(bp)[:-6]
            for line in open(bp, encoding='utf-8'):
                s = json.loads(line)
                src_checked += 1
                k, en = s['k'], s['en']
                if k not in tr:
                    errors.append(f'{b}: 누락된 번역 ({k}, {s["id"]})')
                    continue
                ko = tr[k]
                if TAG.findall(ko) != TAG.findall(en):
                    errors.append(f'{b}/{tr_file[k]}: 태그 불일치 ({k}, {s["id"]}) en={TAG.findall(en)} ko={TAG.findall(ko)}')
                if Counter(PH.findall(TAG.sub('', ko))) != Counter(PH.findall(TAG.sub('', en))):
                    errors.append(f'{b}/{tr_file[k]}: 플레이스홀더 불일치 ({k}, {s["id"]})')

    print(f'검사 완료: 파일 {len(files)}개, 고유 번역 {len(tr)}줄'
          + (f', 원문 대조 {src_checked}줄' if src_checked else ' (원문 미추출 상태 — 구문·형식만 검사)'))
    if errors:
        print(f'[실패] 오류 {len(errors)}건:')
        for e in errors[:50]:
            print('  -', e)
        if len(errors) > 50:
            print(f'  ... 외 {len(errors) - 50}건')
        sys.exit(1)
    print('[통과] 모든 검사를 통과했습니다.')


if __name__ == '__main__':
    main()
