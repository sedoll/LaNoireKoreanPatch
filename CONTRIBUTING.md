# 번역 참여 · 검수 가이드

L.A. Noire 한글패치의 오역 교정, 말투 다듬기, 용어 통일 기여를 환영합니다!
번역 작업과 검증, 인게임 테스트 도구는 **Python 3 표준 라이브러리만으로 동작**하므로 별도 패키지를 설치할 필요가 없습니다.

작업 전에 [translation_guide.md](translation_guide.md)의 태그 규칙·말투 기준·용어집을 먼저 확인해 주세요.

> **저작권 안내**: 게임 원본 영어/일본어 텍스트는 저작물이므로 저장소에 올리지 않습니다. `source/`와 `work/` 폴더는 `.gitignore`에 등록되어 있으며, PR에는 `translation/` 아래의 번역 파일만 포함되어야 합니다.

---

## 1. 게임에서 원본 텍스트 추출

L.A. Noire가 설치된 PC에서 저장소를 클론한 뒤 아래 명령 한 줄을 실행합니다.
(이미 한글패치가 설치된 상태여도 영어 원문 슬롯은 건드리지 않으므로 정상 추출됩니다.)

```bash
python tools/extract.py
```

- Steam 라이브러리에서 게임 폴더를 자동으로 찾습니다.
- 자동 탐지에 실패하면 `--game` 옵션이나 환경 변수 `LANOIRE_DIR`로 경로를 지정하세요.
  ```bash
  python tools/extract.py --game "C:\Program Files (x86)\Steam\steamapps\common\L.A.Noire"
  ```
- 실행이 끝나면 `source/strings.jsonl`과 29개 배치(`source/batches/b000.jsonl`~`b028.jsonl`)가 생성됩니다.

---

## 2. 원문(영어) + 번역(한국어) 나란히 내보내기

`translation/*.jsonl`에는 해시 키(`k`)와 한국어 번역(`ko`)만 들어 있습니다.
원문과 화자 ID를 함께 보며 수정하려면 `tools/export_review.py`로 `work/` 폴더에 내보냅니다.

```bash
# 사건·카테고리 코드 목록 확인 (pt006, at001, ah002, ui 등)
python tools/export_review.py --list-cases

# 특정 사건을 엑셀용 CSV(UTF-8 BOM)로 내보내기 -> work/case_pt006.csv
python tools/export_review.py --case pt006

# AI(Claude, GPT, Gemini, Ollama 등) 검수용 JSONL로 내보내기 -> work/case_pt006.jsonl
python tools/export_review.py --case pt006 --format jsonl

# 특정 배치(b000~b028) 내보내기
python tools/export_review.py --batch b024

# 특정 화자 대사를 앞뒤 1줄 문맥과 함께 내보내기
python tools/export_review.py --speaker patrolmandunn --context 1

# 특정 영문/한글 문구 검색해서 내보내기
python tools/export_review.py --search "칼루"
```

---

## 3. 번역 수정하기

### 방법 A: 엑셀·스프레드시트(CSV)로 직접 수정
1. `work/*.csv`를 엑셀이나 편집기에서 엽니다.
2. `en`(영어 원문)과 `ko`(현재 번역)를 보고, 고칠 문장의 **`new_ko` 열**에 수정문을 입력합니다. (`new_ko`를 비워 두면 기존 번역이 유지됩니다.)
   - `[2s]`, `[BR]`, `[ACCEPT|PCSELECT]` 같은 대괄호 태그와 `%s`, `%d`, `µ`는 원문과 **개수·순서·철자**가 똑같아야 합니다.
   - 셀 안에 실제 줄바꿈(`Enter`)을 넣지 마세요.

### 방법 B: 개인 AI 도구(Claude, GPT, Gemini, Ollama 등)로 사건 단위 검수
1. `python tools/export_review.py --case <사건코드> --format jsonl`로 원문·화자 ID·현재 번역이 담긴 JSONL을 생성합니다.
2. `translation_guide.md`와 함께 사용 중인 AI 도구에 전달해 수정본을 아래 형식 중 하나로 받습니다.
   - JSONL: `{"k": "해시키12자리", "ko": "수정된 번역"}`
   - JSON 객체: `{"fixes": [{"k": "해시키12자리", "ko": "수정된 번역"}, ...]}` 또는 `{"해시키12자리": "수정된 번역"}`

---

## 4. 수정본 반영 및 자동 검증

수정한 파일을 `tools/import_review.py`로 가져오면 태그·플레이스홀더·줄바꿈을 검증한 뒤 해당하는 `translation/*.jsonl`에 자동 반영합니다.

```bash
# 1) 실제 저장 전 변경 내역·오류 미리 확인
python tools/import_review.py work/case_pt006.csv --dry-run

# 2) translation/*.jsonl에 반영
python tools/import_review.py work/case_pt006.csv

# 3) 전체 번역 파일 최종 검증 (원문 대조 포함)
python tools/check_translations.py
```

---

## 5. 게임에 바로 적용해 테스트하기

폰트를 다시 빌드하지 않아도(별도 패키지 설치 없이) 수정한 번역을 게임에 바로 적용해 확인할 수 있습니다.

1. 최신 [Releases](../../releases)에서 배포 zip을 한 번 받아 압축을 풀어 둡니다.
2. 아래 명령으로 해당 폴더의 `data/translation.json`을 내 수정본으로 갱신합니다.
   ```bash
   # data/translation.json만 갱신 (이후 한글패치_설치.bat 실행)
   python tools/apply_local.py --patch-dir "C:\경로\LANoire_KoreanPatch_v1.1"

   # 갱신과 동시에 게임에 즉시 패치 적용 (게임·PlayLAN 종료 상태)
   python tools/apply_local.py --patch-dir "C:\경로\LANoire_KoreanPatch_v1.1" --install
   ```

---

## 6. Pull Request 제출

1. `git status`로 `translation/` 아래 파일만 변경되었는지 확인합니다(`source/`, `work/`는 커밋되지 않아야 함).
2. `python tools/check_translations.py`가 `[통과]`를 출력하는지 확인합니다.
3. 어떤 사건·부분의 오역/말투를 고쳤는지 간단히 적어 Pull Request를 열어 주세요. (PR 생성 시 GitHub Actions가 JSON 구문·태그·형식 검사를 자동으로 실행합니다.)
