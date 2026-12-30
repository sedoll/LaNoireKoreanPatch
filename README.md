# L.A. Noire 비공식 한글패치

**L.A. Noire** PC판(Steam, 락스타 게임즈 런처)용 비공식 한글패치입니다.
대사 자막, 수첩, 메뉴, 튜토리얼, 단서 설명 등 게임 내 텍스트 약 2만 2천 문장을 한국어로 옮겼습니다.

- 본편 전 사건 + DLC 사건 포함
- 필기체(수첩·대화 기록)는 나눔손글씨 펜, 그 밖의 UI는 Noto Sans KR
- 이미지로 그려진 수첩 글자(제목, 항목 이름, 버튼)도 한글로 번역 (v1.2부터)
- 게임 원본 파일을 수정하지 않음 → 락스타 런처의 서명 검사와 파일 자동 복구에 걸리지 않음 (v1.2부터)
- 원클릭 제거 지원

> 번역은 기계 번역(Claude, Gemma)을 바탕으로 했습니다. 어색한 문장이나 오역을 발견하면 [이슈](../../issues)로 알려 주세요.

## 스크린샷

| 대사 자막 | 튜토리얼 |
|---|---|
| ![대사 자막](images/subtitle.jpg) | ![튜토리얼](images/tutorial.jpg) |
| **수첩 (이미지 글자까지 한글화)** | **일시정지 메뉴** |
| ![수첩](images/notebook.jpg) | ![일시정지 메뉴](images/pause_menu.jpg) |

## 설치

> 아래 내용은 **v1.2 이상** 기준입니다. v1.1 이하는 ZIP 안의 `사용법.txt`를 봐 주세요.

1. [Releases](../../releases)에서 `LANoire_KoreanPatch_vX.X.zip`을 받아 압축을 풉니다.
2. 게임을 **한 번 실행했다가 종료**합니다(설정 파일 `settings.ini`를 만들기 위해서입니다).
3. **`한글패치_설치.bat`** 을 더블클릭합니다. 디스크 공간이 약 2GB 필요합니다.
   - 게임 폴더는 자동으로 찾습니다. 못 찾으면 경로를 입력하라고 나옵니다.
   - 게임이 `Program Files` 아래에 있으면 관리자 권한 요청 창이 뜰 수 있습니다.
4. 평소처럼 게임을 실행합니다.

파이썬이 포함되어 있어서 따로 설치할 것은 없습니다.

### 락스타 런처 단독판

설치 방법은 같고, 런처를 다시 켜도 다시 패치할 필요가 없습니다.
v1.2가 단독판에서 정상 작동하고 런처를 껐다 켜도 한글이 유지되는 것을 **사용자 제보로 확인했습니다** ([이슈 #4](../../issues/4)). 제작자에게는 단독판이 없으니 안 되는 점이 있으면 [이슈](../../issues)로 알려 주시거나 PR을 보내 주세요.
Steam판과 단독판이 둘 다 있으면 Steam판에 설치합니다. 단독판에 설치하려면 압축을 푼 폴더를 단독판 게임 폴더 안에 넣고 실행하세요.

### 새 버전으로 업데이트
이전 버전이 설치되어 있어도 새 버전의 **`한글패치_설치.bat`** 을 바로 실행하면 됩니다.
v1.1 이하는 원본 파일을 직접 수정했으므로, 같은 상위 폴더(예: `다운로드`)에 남아 있는 이전 버전의 `backup` 폴더를 찾아 원본을 되돌립니다. 백업이 없어도 설치는 됩니다.

## 제거

**`원본_복구.bat`** 을 실행하면 원래 영어 상태로 돌아갑니다.

## 주의사항

- **비공식 팬 패치입니다.** 사용에 따른 책임은 사용자에게 있습니다.
- **대상 버전**: Steam판 L.A. Noire(락스타 게임즈 런처 연동, `LANoire.exe` 2675 빌드)에서 확인했습니다. 락스타 런처 단독 구매판은 사용자 제보로 작동을 확인했습니다. L.A. Noire: The VR Case Files, 리마스터판(2017), Epic판은 확인하지 않았습니다.
- **설치·제거는 게임을 완전히 끈 상태에서** 하세요. 게임 창을 닫아도 `LANoire.exe`가 작업 관리자에 남아 있는 경우가 있습니다.
- **설치 전에 게임을 한 번 실행**해야 `settings.ini`가 만들어집니다. 없으면 언어 설정을 바꾸지 못합니다.
- **게임 폴더의 `update` 폴더와 `dinput8.dll`을 지우지 마세요.** 한글 파일과, 게임이 그 파일을 읽게 해 주는 [Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader)입니다.
- **게임 언어 설정을 바꾸지 마세요.** 게임은 Russian으로 설정되어 있어야 한글이 나옵니다. Steam 실행 옵션에 언어 관련 옵션도 넣지 마세요.
- **다른 모드와 함께 쓰는 경우** `out.wad.pc`, `cases.big.pc`, `dlc.dlc*.big.pc`를 바꾸는 모드와는 충돌합니다. `update` 폴더에 같은 이름의 파일이 있으면 덮어씁니다.
- **세이브 파일은 수정하지 않습니다.** 패치 전후의 세이브를 그대로 이어서 쓸 수 있습니다.
- **Steam 도전과제(업적)도 정상적으로 달성됩니다.** v1.1을 적용한 상태에서 업적 달성을 직접 확인했습니다.
- **번역 품질**: 기계 번역 기반이라 말투가 사건마다 조금 다르거나 어색한 문장이 있을 수 있습니다.
- **bat 실행 시 Windows SmartScreen 경고**가 뜰 수 있습니다. `추가 정보 → 실행`을 누르면 됩니다. 포함된 `python\python.exe`는 python.org 공식 임베드 배포판(Python Software Foundation 서명)입니다.
- 패치 파일을 유료로 판매하거나 유료 배포물에 포함하지 마세요(나눔글꼴 라이선스 조건 포함).

## 자주 묻는 질문

**게임 언어가 Russian으로 바뀌어요.**
정상입니다. 현재 버전의 `LANoire.exe`는 일본어를 강제로 영어로 되돌리고, 런처는 수정된 exe의 실행을 거부합니다(오류 코드 7002.1).
그래서 이 패치는 러시아어 슬롯에 한국어를 넣고, 러시아어용 폰트를 한글 폰트로 연결하는 방식으로 동작합니다.

**한글이 안 나오고 영어로 나와요.**
- Steam 실행 옵션에 `-L Japanese` 같은 언어 옵션이 있다면 지워 주세요.
- `문서\Rockstar Games\L.A. Noire\settings.ini`의 `Language:`가 `Russian`인지 확인해 주세요.

**한글패치를 쓰면 Steam 업적이 막히나요?**
아니요. 패치 적용 상태에서도 Steam 업적이 정상적으로 달성되는 것을 확인했습니다.

**게임 업데이트 후 한글이 사라졌어요.**
`한글패치_설치.bat`을 다시 실행하세요. 업데이트된 원본으로 한글 파일을 새로 만듭니다.

## 동작 방식

원본 `final/pc`의 파일 10개를 `update/final/pc`로 복사해 그 사본만 고칩니다. 게임을 실행하면 Ultimate ASI Loader(`dinput8.dll`)가 원본 대신 사본을 열게 합니다.

| 대상 | 내용 |
|---|---|
| `update/final/pc/out.wad.pc` | UI 문자열(`root.atb`)의 러시아어 필드를 한국어로 교체, 폰트 정의 10개의 러시아어 항목을 한글 폰트로 연결, 일본어 폰트 2종을 한글 폰트로 교체, 수첩 이미지에 한글 글자를 덧씌움, 그 밖에 키릴 문자가 그려진 UI 이미지를 영어판 이미지로 교체 |
| `update/final/pc/cases.big.pc`, `dlc.dlc*.big.pc` | 사건별 문자열 테이블(ATB)의 러시아어 필드를 한국어로 교체. 수정한 항목만 아카이브 끝에 덧붙이고 목차를 새로 씀 |
| `settings.ini` | `Language:Russian` |

번역이 없거나 원문과 `[2s]`, `[ACCEPT|PCSELECT]` 같은 태그가 맞지 않는 문장은 영어 원문을 그대로 씁니다.

## 번역 참여 · 오역 수정

오역 제보는 [이슈](../../issues)로 남겨 주셔도 되고, 직접 번역·검수에 참여해 Pull Request를 보내 주실 수도 있습니다.
게임에서 원문을 추출해 엑셀(CSV)이나 개인 AI 도구(JSONL)로 검수한 뒤 다시 반영·인게임 테스트하는 전체 도구가 `tools/`에 포함되어 있습니다.

자세한 방법은 **[번역 참여 가이드 (CONTRIBUTING.md)](CONTRIBUTING.md)** 와 **[번역 규칙·용어집 (translation_guide.md)](translation_guide.md)** 를 참고해 주세요.

```bash
python tools/extract.py                        # 게임에서 영어 원문 자동 추출 (source/)
python tools/export_review.py --case pt006     # 사건별 원문+번역 CSV/JSONL 내보내기 (work/)
python tools/import_review.py work/case_pt006.csv  # 수정본 검증 후 translation/에 자동 반영
python tools/check_translations.py             # 전체 번역 구문·태그·플레이스홀더 검증
python tools/apply_local.py --patch-dir <폴더>  # 수정 번역 바로 테스트 적용
```

## 저장소 구성

```
installer/         배포용 설치 프로그램 (표준 라이브러리만 사용) 과 bat 파일
tools/             개발·번역 기여 도구
  extract.py         게임 아카이브에서 영어/일본어 원문 추출 (Steam 경로 자동 탐지)
  make_batches.py    추출 원문을 29개 배치(source/batches)로 분할
  export_review.py   사건·배치·화자·검색어별 원문+번역 나란히 내보내기 (CSV / JSONL)
  import_review.py   수정한 CSV / JSONL / JSON을 검증 후 translation/에 반영
  check_translations.py  전체 번역 파일 구문·누락·태그·플레이스홀더 통합 검증 (CI 연동)
  check_batch.py     특정 배치 또는 전체 배치 원문 대조 검사
  apply_local.py     수정 번역을 translation.json으로 묶어 로컬 패치 폴더에 바로 적용
  fontgen.py / dxt5.py / ...  한글 비트맵 폰트 생성 도구
  notebook_texture.py         수첩 이미지의 한글 글자 생성 도구
translation/       번역 데이터 - bNNN_*.jsonl ({"k": 영어 원문 sha1 앞 12자리, "ko": 번역}), id_overrides.json
fonts/             나눔손글씨 펜 (+ 라이선스)
translation_guide.md  번역 규칙·용어집
CONTRIBUTING.md    번역 참여·검수 가이드
build_release.py   배포 zip 생성
```

게임에서 추출한 영어/일본어 원문은 게임 저작물이라 저장소에 포함하지 않았습니다. 배포용 zip을 직접 빌드하려면 게임이 설치된 PC에서 아래 순서로 진행합니다(Python 3, `numpy`, `Pillow` 필요).

```bash
python tools/extract.py                        # 게임에서 원문 추출 + 배치 생성
python tools/check_translations.py             # 전체 번역 검증
python build_release.py --version 1.2          # dist/ 에 배포 zip 생성
```

`build_release.py`는 `build/python-3.13.17-embed-amd64.zip`(또는 `--python-dir`로 지정한 임베드 Python 폴더)과 `build/dinput8.dll`([Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader/releases)의 Win32용, `--asi-loader`로 지정 가능)을 패키지에 포함합니다.

## 크레딧 · 라이선스

- 아카이브 포맷 분석 참고: [Baromir19/LANoireTools](https://github.com/Baromir19/LANoireTools)
- UI 글꼴: Noto Sans KR — SIL Open Font License 1.1
- 필기체 글꼴: 네이버 나눔손글씨 펜 — 이 패치에는 네이버에서 제공한 나눔글꼴이 적용되어 있습니다. ([라이선스](fonts/NanumPen_LICENSE.txt))
- 파일 로더: [Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader) — MIT License ([라이선스](licenses/UltimateASILoader_LICENSE.txt))
- 파이썬 런타임: Python 3.13 embeddable — PSF License

L.A. Noire는 Rockstar Games / Take-Two Interactive의 상표입니다. 이 패치는 비공식 팬 패치이며 Rockstar Games와 관련이 없습니다.
게임 아카이브 파일은 배포하지 않으며, 사용자의 게임 파일로 한글 파일을 만드는 방식으로 동작합니다.
(패치용 폰트에는 게임 원본 폰트의 영문·버튼 아이콘 글리프가 함께 들어 있습니다.)
