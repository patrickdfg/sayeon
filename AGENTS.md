# 작업 규칙

이 저장소를 맡은 사람(또는 AI 도구)이 먼저 읽는 문서다.
Codex 는 `AGENTS.md`, Claude Code 는 `CLAUDE.md` 를 자동으로 읽는데,
규칙이 갈라지지 않도록 **내용은 이 파일 하나에 둔다**(`CLAUDE.md` 는 여기를 가리킨다).

## 두 대에서 번갈아 쓴다 (집 / 사무실)

같은 저장소를 컴퓨터 두 대에서 번갈아 쓰기 때문에, **다른 쪽에서 이미 올려 둔
변경을 덮어쓰지 않도록** 아래를 지킨다.

- **시작할 때: 먼저 `git pull` 하고 시작한다.**
  파일을 읽거나 고치기 전에 먼저 받아 온다. 다른 컴퓨터에서 사연을 추가했거나
  기능을 고쳐 뒀을 수 있다.
- **끝낼 때: 커밋하고 푸시한다.**
  작업을 마쳤으면 반드시 `git push` 까지 한다. 푸시하지 않고 두면 다음에
  다른 컴퓨터에서 이어서 할 때 충돌한다.

```bash
git pull origin main     # 시작할 때
git push origin main     # 끝낼 때
```

푸시가 거부되면(다른 쪽에서 먼저 올렸을 때) 억지로 밀지 말고 `git pull` 로
받아 온 뒤 합치고 다시 올린다.

## 사이트 구성

GitHub Pages 로 <https://patrickdfg.github.io/sayeon/> 에 올라간다.
페이지가 상단 탭(성령사연 / 월명동사연 / 말씀)으로 이어져 있다.

| 경로 | 내용 | 데이터 |
| --- | --- | --- |
| `index.html` | 성령 사연 (2026 / 2025 두 해) | `sayeon.json`, `sayeon2025.json` |
| `stones/index.html` | 월명동 돌과 나무 이야기 | `stones/stones.json` + `stones/img/` |

**말씀 자료는 별도 저장소 `malsseum`에서 관리한다.** 설치 앱에서 여는 말씀 화면은
`/sayeon/malsseum/`이고, 원고는 `/malsseum/malsseum.json.enc`, 녹음·현수 음성과
시간표는 `/malsseum/audio/`에서 가져온다. 2026-10-04 사용자 결정으로 이 구조를 유지한다.
말씀 탭·검색·저장칸은 모두 `/sayeon/malsseum/`으로 연결한다.
화면 코드 변경 시 이 저장소의 `malsseum/index.html`과 별도 저장소의 `index.html`을
동일하게 갱신한다. 원고·음성은 복제하지 않는다. PWA scope는 `/sayeon/`이다.
2020~2023 말씀은 `/malsseum/malsseum_old.json.enc`(글만, 편 번호 1000부터, 연도 탭)이다.
검색·저장칸도 이 파일을 함께 읽는다. 자세한 것은 malsseum 저장소 `AGENTS.md`.

음성 파일은 `audio/` 에 편 번호로 넣는다.
JSON 항목에 `"audio": "audio/22.m4a"` 처럼 적어 두면 그 편은 그 파일을 틀어 주고,
없으면 브라우저가 그 자리에서 읽어 준다(기기 TTS).

## 자주 하는 일: 새 사연 올리기

원고(붙여넣은 글 / hwp / pdf)를 받으면 순서는 이렇다.

1. `git pull origin main`
2. `sayeon.json` 맨 뒤에 항목을 붙인다 — `{"no", "title", ("audio"), "paragraphs"}`
   - `paragraphs` 는 **문단(연) 단위 배열**이고, 각 문단은 줄들의 배열이다.
     원고의 빈 줄이 문단 경계, 빈 줄 없이 이어진 줄들은 한 문단 안의 줄들이다.
   - 붙여넣은 글은 줄바꿈이 뭉개져 오기도 한다. **pdf 로 받으면 원래 줄 나눔이
     그대로 보이니** 그쪽이 정확하다.
3. 음성이 있으면 `audio/<번호>.m4a|mp3` 로 넣고, 없으면 아래 TTS 로 만든다.
4. 음성이 있는 편은 `python build_sync.py base` 로 문단 시간표를 만든다.
5. 커밋·푸시하고, 배포(Actions)가 끝나면 실제 주소에서 확인한다.

```bash
gh run list --repo patrickdfg/sayeon --limit 3      # 배포 끝났는지
```

## 스킬 — 다른 AI 에서 올리기 (2026-11-15)

`skills/seongnyeong-sayeon-upload/` 에 올리기 전체(글 등록·육성·말씀·-16 규칙·확인)를 스킬로 담았다.
`SKILL.md` 가 본문, `references/` 가 상세, `scripts/validate_job.py`(작업표 검사)·`check_audio.py`(-16 측정), `chatgpt-instructions.md` 가 ChatGPT 등에 붙여 넣는 요약본이다.
Claude Code 에는 `.claude/skills/seongnyeong-sayeon-upload/` 로도 복사해 등록해 두었다(`/seongnyeong-sayeon-upload` 로 부른다).
**올리기 절차를 고치면 `skills/` 와 `.claude/skills/` 두 곳을 같이 고친다**(복사본이라 한쪽만 고치면 어긋난다).

## 설정 맨 아래 '관리자 로그인 (Google)' 버튼 (2026-12-06)

설정 화면 맨 아래(고민 상담 버튼 밑)에 버튼을 두었다(`settings.js`, 세 곳 공통). 누르면 `/sayeon/admin/#login` 으로 가고, 관리자 페이지가 `#login` 을 보고 곧바로 Google 로그인(Supabase OAuth)을 시작한다. 로그인 뒤 돌아오면 기존대로 `get_analytics_dashboard` 로 **서버가** 관리자 여부를 확인한다 — 관리자 목록은 Supabase 의 `analytics_admin_emails`(소문자 이메일)이고, 거기 없는 계정은 통계·올리기·AI 회원 관리를 열 수 없다. 버튼이 모두에게 보여도 입구일 뿐 권한을 주지 않는다.
- 내 Google 계정으로 들어가려면 그 이메일이 `analytics_admin_emails` 에 있어야 한다(없으면 Supabase SQL Editor 에서 추가, docs/ADMIN_AI_TEST.md).
- 안드로이드 앱(WebView)에서는 Google 이 로그인을 막을 수 있다(`disallowed_useragent`). 그때는 크롬으로 연다. 실제 폰에서는 확인하지 못했다.
- `settings.js` 를 고쳤으므로 `?v=15` 로 올리고 말씀 저장소 사본도 맞췄다.

## 모바일 Work에서 성령사연 자동 게시

ChatGPT Work가 잠근 작업표 `work-upload/<편번호>.json.enc` 를 main에 올리면
`.github/workflows/work-upload.yml`이 현수 TTS, 문단 시간표, 데이터 연결과 Pages
재배포까지 처리한다. 작업표와 모바일에서 쓸 요청문은 `work-upload/README.md`에 있다.

- 이 저장소는 2026년 성령사연만 받는다. 2027년 것은 `sayeon2027` 저장소에 올린다.
- Work는 원고의 빈 줄을 문단 경계로 보존해야 한다.
- 기존 편을 덮어쓰지 않는다. 의도적인 교체에만 `replace: true`를 쓴다.
- 성공한 작업표는 자동으로 삭제되고 생성 결과가 main에 커밋된다.

### 2027년부터는 해마다 저장소를 나눈다 (2027-01-01)

수요·주일 말씀도 `patrickdfg/malsseum2027` 로 나눈다(화면은 `malsseum/index.html` 의 `NEW_URL`·`YEAR_BASE`, 편 번호는 2001부터). 두 화면 모두 2027년 글이 하나라도 있으면 2027년을 먼저 열고, 없으면 단추를 감추고 2026년을 연다.

Pages 한 사이트 한도(1GB)에 가까워져 2027년 원고·음성은 `patrickdfg/sayeon2027` 에 둔다. 편 번호는 1부터 새로 시작한다. 화면은 여기(`/sayeon/`) 하나이고 같은 주소(출처)라 그대로 불러온다.

- 화면: `index.html` 의 `YEAR_URLS`(원고)·`YEAR_BASE`(음성·사진·시간표 위치)·연도 단추. 검색 목록은 `index.html`·`malsseum/index.html`(말씀 저장소 사본도)·`stones/index.html`, 저장칸은 `saved/index.html`, 올리기는 `upload/index.html` 의 `YEARS`. 새해에는 이곳들에 한 줄씩 더한다.
- 주소에 `n` 만 있고 `y` 가 없으면 2026년 편으로 본다(옛 알림·공유 주소).
- 알림: 비밀값이 이 저장소에만 있어 `push-notify-2027.yml` 이 15분마다 `sayeon2027/latest.json` 을 보고 보낸다. 보낸 기록 열쇠는 `2027-<번호>`.
- 도구(`tools/`)는 sayeon2027 에 사본이 있다. 고치면 둘을 같이 맞춘다. 맡은 해는 그 저장소의 `year.txt` 로 가린다(없으면 2026).
- **AI 상담·챗봇은 아직 2027년 편을 찾지 않는다.** `admin/ai-core.mjs` 의 `SOURCES` 와 Supabase `admin-ai` 함수의 허용 목록에 `sayeon2027` 을 함께 넣고 함수를 다시 배포해야 한다. 화면만 먼저 고치면 서버가 근거를 거절한다.

### 원고는 잠가서 올린다 (2027-01-01)

저장소가 공개라 평문 작업표·한글 원고를 올리면 처리 뒤 지워도 git 기록에 남는다. 그래서 **잠근 것만 올린다.**

- 잠그기: `python tools/inbox_crypt.py <저장소 바깥 평문> <낼 파일.enc>`. 공개 열쇠(`inbox-key.json` 의 `pub`)로 잠그므로 암호가 필요 없다. 앱은 `upload/seal.js` 가 같은 일을 한다(두 파일의 형식을 같이 맞춘다). 열쇠를 못 받으면 앱은 올리지 않는다.
- 풀기: GitHub Actions 만 한다. 푸는 열쇠는 `inbox-key.json` 의 `key` 이고 `SAYEON_PASS` 로 잠겨 있다. **암호를 바꾸면** `python tools/inbox_crypt.py --new-key ../malsseum ../sayeon2027 ../malsseum2027` 으로 두 저장소 열쇠를 새로 만든다.
- 푸는 열쇠의 세기는 `SAYEON_PASS` 만큼이다(`sayeon.json.enc` 와 같다). 지금 암호는 짧아서 작정한 사람은 풀 수 있다.
- 평문 `work-upload/*.json` 은 `.gitignore` 로 막았다. 그래도 올라오면 처리는 하되 경고를 찍는다.
- 실행 기록(Actions 로그)도 공개다. 원고 글·받아쓴 글을 `print` 하지 않는다.
- 2027-01-01 이전 평문과, 음성 파일은 그대로 공개돼 있다.

### 앱에서 올리기 (`/sayeon/upload/`, 2026-10-09)

사용자 요청으로 만든 숨은 화면이다. 설정·탭에는 링크가 없고 주소로만 연다.
원고를 붙여 넣으면 화면이 잠가서 GitHub API 로 `work-upload/<번호>.json.enc` 를 main 에 올리고, 위 자동 게시가 이어서 돈다.

- 토큰은 GitHub 세부 토큰(sayeon·malsseum 저장소, Contents 읽기·쓰기, Actions 읽기)이며 그 기기 `localStorage.sayeonGhToken` 에만 둔다. 코드·문서·저장소에는 넣지 않는다.
- 이미 있는 편의 교체(`replace`)는 이 화면에서 지원하지 않는다.
- **육성 녹음 칸(2026-11-15)**: 사연 탭 '육성 녹음(있으면)'에 `.m4a` 를 고르면 글이 게시된 뒤 `recording-upload/<번호>.m4a` 로 이어서 올린다(20MB 까지, 한 번에).
  커밋 글의 **`[원본]`** 표시를 보고 `publish-recording.yml` → `tools/publish_recording.py` 의 `prepare_raw()` 가 **잡음은 그대로 두고 음량만** -16 LUFS·64kbps 모노 48kHz·꼭대기 -1.0 dBFS 이하로 맞춘 뒤 원고에 연결하고 문단 시간표를 만든다.
  이미 있는 편에는 원고 칸을 비우고 녹음만 골라 붙일 수 있다(이미 육성이 있으면 바꿀지 묻는다). 표시 세 가지 — `[소리크기]`(이미 맞춘 파일, 그대로), `[원본]`(음량만 맞춤), 없음(예전 방식: 잡음 제거까지).
- **현수 음성 -16 자동(2026-11-15)**: `work-upload.yml` 이 글을 게시한 뒤 새로 생긴 `audio/*.mp3` 를 `python tools/loud16.py --fix-new` 로 -16 LUFS 에 맞춘다(실패해도 게시는 막지 않는다).
  `loud16.py` 는 `--fix 파일…`(제자리 보정)도 받는다. 말씀 탭(malsseum)의 mp3 도 `mal-upload` 처리(`process_mal_upload.py` 의 `normalize()`)가 올릴 때 -16 으로 맞춘다(2026-11-15). **단, 2026-12-23 에야 서버에서 실제로 돌게 고쳤다**(서버에 ffmpeg 가 없어 그전까지는 '맞추지 못해 보낸 그대로 씁니다' 경고만 내고 지나갔다 — malsseum `mal-upload.yml` 에 `imageio-ffmpeg` 를 더함).
- 제목 줄(`2026년 성령 사연|말씀 <번호>`)은 `process_work_upload.py` 와 화면이 같은 규칙으로 뺀다. 한쪽을 고치면 다른 쪽도 맞춘다.
- '말씀' 탭(2026-10-09): 한글(.hwp)과 mp3 를 `malsseum` 저장소 `mal-upload/<묶음>/` 에 올린다(녹음은 6MB 조각). 처리는 그 저장소의
  `mal-upload.yml`·`tools/process_mal_upload.py` 가 한다(자세한 것은 malsseum `AGENTS.md`). 그래서 토큰은 sayeon·malsseum 둘 다 골라야 한다.
  `?dry=1` 로 열면 시험 실행(자료에 넣지 않음)이다.

## 월명동 가이드 녹음 (2026-10-09)

월명동 돌 제목 줄 바로 아래에 '가이드 녹음' 한 줄(듣기 버튼·재생 위치·시간)을 둘 수 있다. 기본 듣기(`RECORDED_AUDIO`)와 따로 돈다.

- 파일은 `stones/audio/<번호>-guide.mp3` 로 올리고, `stones/index.html` 의 `GUIDE_AUDIO = {"105":"audio/105-guide.mp3"}` 처럼 적는다. 적은 돌에만 줄이 나온다(처음엔 비어 있다).
- 기본 듣기를 누르면 가이드가, 가이드를 누르면 기본 듣기가 멈춘다. 가이드에는 문단 따라가기(시간표)가 없다.
- 소리 파일과 `GUIDE_AUDIO` 키는 돌 번호에 묶여 있다. 돌 번호를 다시 매기면 `RECORDED_AUDIO` 와 함께 맞춘다.

## 새 사연 알림 (안드로이드)

설정 맨 위 **새 사연 알림 → 받기**를 누른 기기로, 새 성령사연(2026)이 올라오면
"새 성령 사연 — 성령 사연 168 이(가) 올라왔습니다" 알림이 가고, 누르면 그 편이 열린다.
안드로이드 크롬·삼성 인터넷은 된다. 아이폰은 홈 화면에 추가한 앱에서만,
카카오톡 안 브라우저는 안 된다.

| 파일 | 하는 일 |
| --- | --- |
| `settings.js` | '받기' 단추. 기기를 Supabase 명단에 올리고 내린다. 공개 열쇠 `VAPID_PUBLIC` 이 있다 |
| `sw.js` | 휴대폰에 온 알림을 띄우고, 누르면 `#n=편번호` 로 연다. 파일을 저장해 두지 않는다. **말씀 알림도 이 워커가 띄운다** |
| `tools/send_push.py` | 마지막 편을 명단에 보낸다. `--test` 는 시험 알림 |
| `supabase-push.sql` | 명단 표와 함수. Supabase SQL Editor 에서 한 번 실행해 두었다 |
| `work-upload.yml` 마지막 단계 | 자동 게시가 끝나면 보낸다 |
| `push-notify.yml` | 컴퓨터에서 `sayeon.json.enc` 를 직접 올렸을 때 보낸다. 손으로 돌리면 시험 알림 |

- **말씀(`malsseum`)도 이 명단을 같이 쓴다.** 같은 호스트라 같은 출처이고, 구독은
  `/sayeon/sw.js` 하나에 매여 있다. 말씀 저장소에는 `sw.js` 가 없고 보내는 쪽
  (`tools/send_push.py`·`push-notify.yml`)만 따로 두었다. 그래서 **알림 모양이나 누를 때
  동작을 고치면 말씀 알림도 같이 바뀐다.** `push_sent` 에서 말씀은 `mal-` 을 붙여 가른다.
  '받기'는 하나뿐이라 사연만 끄고 말씀만 받는 것은 안 된다.
- **같은 편은 한 번만 보낸다.** 보내기 전에 Supabase `push_sent` 에 편 번호를 먼저 적고,
  이미 있으면 건너뛴다. 그래서 두 일꾼이 겹쳐 돌거나 같은 편을 고쳐 올려도 또 가지 않는다.
- **사이트에 새 원고가 올라간 것을 확인하고 보낸다**(최대 10분 기다림). 알림을 눌렀는데
  옛 목록이 보이면 안 되기 때문이다.
- 저장소 비밀값: `VAPID_PRIVATE_KEY`(알림 서명), `PUSH_TOKEN`(명단 읽기).
  **없으면 알림만 건너뛰고 게시는 그대로 된다.**
  토큰을 바꾸면 `supabase-push.sql` 의 `push_admin` 해시도 바꿔 다시 실행한다.
- **처음 들어온 기기에는 화면 아래에 한 번 묻는다**("새 사연이 올라오면 알림을 받으시겠어요? [나중에] [받기]").
  성령사연·월명동이 암호를 풀고 들어간 뒤 `SaSettings.askPush()` 를 부른다.
  답하면 `localStorage.sayeonPushAsked` 에 적어 다시 묻지 않는다. 알림이 안 되는 브라우저,
  이미 받거나 막아 둔 기기에는 뜨지 않는다. 브라우저가 몰래 켜는 것은 막아 두어 '기본 받기'는 불가능하다.
- 알림 내용에는 **편 제목만** 넣는다. 원고를 잠가 둔 뜻을 살려 본문은 넣지 않는다.
- 공개 열쇠를 바꾸면 이미 받기를 누른 기기는 모두 다시 눌러야 한다. 되도록 바꾸지 않는다.

## 성령사연 음성(TTS) 운영 지침 (2026-12-25 확정)

사용자가 정한 순서다. 음성 제작·워크플로 수정·버그 대응 때 반드시 지킨다.

**1순위(메인) Gemini 3.8 Flash-Lite TTS**
- 모델 `gemini-3.8-flash-lite-tts`, 주소 `https://generativelanguage.googleapis.com/v1beta/interactions`
  (REST, 머리글 `x-goog-api-key: GEMINI_API_KEY`).
- 목소리 `ko-kr-storyteller-1`(서울 한국어 남성 내레이터).
- style "차분하고 따뜻한 목소리로 천천히, 서두르지 않고, 문장 끝에서 숨을 고르고 문단이 바뀔 때는 길게 쉬어 가며 또박또박 낭독"(2027-01-01 고침)
- **읽는 속도와 쉼은 육성에 맞춘다**(2027-01-01 사용자 요청). 잰 값(가운데)은 아래와 같다.

  | | 말 빠르기(쉼 빼고) | 단어 쉼 | 문장 쉼 | 문단 쉼 |
  | --- | --- | --- | --- | --- |
  | 육성 | 초당 4.7자 | 0.17초 | 0.58초 | 0.88초 |
  | Gemini 받은 그대로 | 초당 5.9~6.2자 | 0.14초 | 0.40초 | 0.54초 |

  - **소리를 많이 늘리지 않는다.** 0.8배로 늘렸더니 테이프가 늘어진 것처럼 들린다고 하셨다(앱이 90% 로 또 늦춰 튼다). 늘림은 `GEMINI_TEMPO_MIN` 0.92배까지만 한다.
  - 나머지는 `tools/pauses.py` 가 **조용한 곳에만 쉼을 더해** 맞춘다. 문단 쉼 1.2초, 문장 쉼 0.6~0.95초. 0.18초보다 짧은 틈은 받침 소리의 막힘일 수 있어 건드리지 않는다.
  - 쉼을 더한 만큼 문단 시간표도 같이 옮긴다. 지침 글(style)만으로는 거의 느려지지 않는다.
  - **음색은 잘 들리면서 따뜻하게**(`GEMINI_TONE`). 육성보다 튀던 2600Hz 둘레를 1.8dB 만 낮추고, 280Hz 둘레(따뜻함)를 2.3dB, 5500Hz 위(또렷함)를 1.5dB 올린다.
    2600Hz 를 3.7dB 깎고 높은 소리까지 낮췄더니 먹먹하다고 하셨다(2027-01-01). 그보다 세게 깎지 않는다.
  - `make_tts.py`·`pauses.py` 는 sayeon·sayeon2027 두 사본을 같이 고친다.
- 열쇠는 Actions 비밀값 `GEMINI_API_KEY`(Google AI Studio 무료 등급). 값은 코드·커밋·로그·문서 어디에도 평문으로 남기지 않는다.

**2순위(예비) 기존 현수 목소리** — edge-tts `ko-KR-HyunsuMultilingualNeural`.
Gemini 가 실패하면(비밀값 없음, 429/401/403/5xx, 시간 초과) 자동으로 넘어간다.

**제외 Azure Speech** — 무료 체험 구독이 2026-12-16 크레딧 만료로 삭제되어 HTTP 401 이 난다.
유료(S0)·종량제 구독은 만들지 않는다. `tools/publish_azure.py`·`azure-publish.yml`·`tts-compare.yml` 의 azure 항목은
지우지 않고 두되, **자동 게시(`work-upload.yml`)에서는 뺐다**(2026-12-25).

**실시간 읽기 금지** — 웹앱(브라우저)에서 Gemini TTS 를 바로 부르지 않는다(키 노출, 무료 등급 하루 약 10회).
새 글을 게시할 때 미리 만든 `audio/<번호>.mp3` + `audio/sync.json`(문단 시간표) 따라읽기로만 운영한다.

**품질·안전**
- 만든 mp3 는 `loud16.py --fix-new` 로 -16.0 LUFS 에 맞춘다.
- 이미 게시된 음성(1~256편)은 따로 말하기 전에는 덮어쓰지 않는다.

**운영 경로 연결(2026-12-25)** — `tools/make_tts.py` 가 **1순위 Gemini 3.8 Flash-Lite TTS → 2순위 현수(edge-tts)** 순서로 만든다.
자동 게시(`work-upload.yml`)와 '남은 편 음성 만들기'(`make-tts-all.yml`)가 둘 다 이 파일을 쓴다.
- Gemini 는 **편당 한 번만** 요청한다(무료 등급 하루 약 10회). 응답에 문장 시각이 없어 `faster-whisper`(base)+`align.py` 로 문단 시간표를 만든다(`build_sync.py` 와 같은 정렬).
- `GEMINI_API_KEY` 가 없거나 401·403·429·5xx·시간 초과·응답 이상(잘림 등)이면 예외 없이 바로 현수로 넘어간다. 현수는 Edge 문장 경계로 시간표를 만든다.
- 워크플로가 비밀값을 `${{ secrets.GEMINI_API_KEY }}` 로 환경변수에 넣는다. 키 값은 로그·커밋·파일 어디에도 출력하지 않는다.
- 2026-12-25 사용자 지시로 257편만 Gemini 5-B 로 다시 만들었다(`audio/257.mp3`, `sync.json` 의 `257.mp3`). 1~256편은 그대로다.

## 음성 만들기 (육성 녹음이 오기 전 임시)

1순위는 **Gemini 3.8 Flash-Lite TTS**(`GEMINI_API_KEY` 가 있을 때), 2순위는 무료 Edge TTS(현수)다.

```bash
python -m pip install "edge-tts>=7.2.8,<8" faster-whisper "av<19"   # 처음 한 번만
cd tools
GEMINI_API_KEY=... python make_tts.py 159   # 한 편 (여러 편은 번호를 나열, 전부는 --all)
python make_tts.py 159                      # 키가 없으면 현수(edge-tts)로 만든다
```

- 모델·목소리·style 은 `tools/make_tts.py` 의 `GEMINI_MODEL`·`GEMINI_VOICE`·`GEMINI_STYLE`, 현수 목소리는 `VOICE` 로 바꾼다.
- **아직 음성이 없는 편을 한꺼번에 만들려면** 깃허브 Actions 의
  "성령사연 남은 편 음성 만들기" 를 돌린다(`.github/workflows/make-tts-all.yml`).
  편 수를 넣어 나눠 돌릴 수도 있고, `work-upload/tts/request.json` 을 올려도 돈다.
  **요청 파일이 없는 푸시는 아무것도 하지 않는다**(요청 파일을 지우는 봇 커밋이 일꾼을 깨워 옛 편 전부를 만들려던 일을 막음, 2026-12-06). 이 길로 만든 mp3 는 일꾼이 `loud16.py --fix-new` 로 -16 에 맞춘다.
  한 편 끝날 때마다 `sayeon.json` 에 바로 연결되므로 중간에 멈춰도
  만든 편은 남고, 다시 돌리면 남은 편부터 이어서 만든다.
- **컴퓨터 목소리로 만든 편은 `"tts": "audio/<번호>.mp3"` 로 적힌다**(아래 '한 편에 음성 둘').
  뷰어는 올린 육성(🎙️)과 현수 목소리(🤖)를 이것으로 가른다.
  현수(남자) `ko-KR-HyunsuMultilingualNeural` — 2순위 예비.
  선희(여자) `ko-KR-SunHiNeural`, 인준(남자) `ko-KR-InJoonNeural`.
- 육성 녹음과 똑같이 **제목을 먼저 읽고** 본문으로 들어간다.
  (뷰어는 `audio` 가 있는 편의 제목을 따로 읽지 않는다)
- 문단 시간표(`audio/sync.json`)는 `make_tts.py` 가 함께 만든다 — Gemini 는 받아쓰기(`faster-whisper` base)+`align.py`,
  현수는 Edge 문장 경계를 그대로 받는다. 새 TTS에는 Whisper `build_sync.py`를 다시 실행할 필요가 없다.

## 올린 날짜 표시와 하이라이트 투명도 (2026-10-19)

- **올린 날짜(`date`, `YYYY-MM-DD`)**: `sayeon.json` 의 편마다 둘 수 있고, 있으면 성령말씀 화면의 제목 아래(`2026.10.19 업로드`)와
  목록 오른쪽(`10/19`)에 작게 보인다. 없으면 아무것도 보이지 않는다. 작업표 처리(`tools/process_work_upload.py`)가 새 편에 오늘 날짜(한국 시각)를
  저절로 넣고, `replace: true` 로 교체해도 처음 날짜를 지킨다.
- 165편~ 은 git 기록에서 처음 나타난 날을 넣었다. **1~164편은 넣지 않았다** — 기록 정리(2026-09-14) 때 한꺼번에 들어와서 실제로 올린 날을 알 수 없다.
- **하이라이트(노랑·초록·파랑)는 투명도 35%**(`rgba(...,.35)`)이고 글자색은 테마를 따른다(`color: inherit`). 예전에는 불투명한 파스텔에 어두운 글자색을 고정해서 진하게 보였다.
  네 화면(성령말씀·말씀·월명동·저장칸)과 말씀 저장소 사본이 같은 값을 쓴다. 색 고르는 동그라미(`.hl-swatch`)는 보이기 쉽게 불투명 그대로다.

## 소리 크기 기준 — 새 음성은 -16 LUFS (2026-11-14 사용자 결정)

- **새로 올리는 소리는 확장자(mp3·m4a·…)와 종류(육성·현수·Melo·말씀)를 가리지 않고 -16 LUFS** 에 맞춘다. 기존에 게시한 음성은 별도 요청 없이는 일괄 변경하지 않는다.
  **월명동 가이드 녹음(`stones/audio/*-guide.mp3`)은 이 규칙에서 뺀다**(사용자 결정, 2026-10-14) — 크기를 재거나 맞추지 않는다.
  듣다가 편을 넘어갈 때 크기가 달라지지 않게 하려는 것이다.
- 측정은 `ebur128`(통합 음량), 목표 통합 음량은 -16 LUFS, 피크는 -2 dBFS 이하로 제한한다. 2단계 `loudnorm` 으로 하면 길이가 바뀌지 않는다.
- 새 소리를 받으면 올리기 **전에** 크기를 재고 어긋나면 맞춘다. `tools/match_volume.py` 는 `sayeon.json` 의 `audio` 만 다룬다.
  `stones/audio` 본문은 도구가 다루지 않으므로 직접 맞추고, 말씀 저장소(`malsseum/audio`)는 그 저장소의 `tools/match_volume.py` 로 맞춘다.
- 2026-10-14 측정 — 성령사연 `audio/` 191개 중앙값 -18.4(현수 138·육성 46 모두 맞음), `stones/audio` 본문 113개 -18.6(맞음).
  가이드 녹음은 24개 중 13개가 -26.7 ~ -14.2 로 제각각이지만 규칙에서 뺐으므로 그대로 둔다. 말씀 저장소 `audio/` 는 75개 중 21개(08xx~10xx 편, -22 ~ -29)가 어긋나 맞췄다.
- **2026-11-01 시험 기록 — 최근 일주일치 -16 LUFS.** 사용자가 "일주일 먼저 -16 으로 올려 들어 보고 결정" 하기로 했다.
  성령말씀 192~211 현수 mp3, 육성 m4a 192~211, 말씀(`malsseum/audio`) 1021·1025 가 -16.0 이다. 나머지는 -18.4 그대로다.
  **2026-11-14부터 새 소리는 -16 LUFS로 맞춘다.** 시험 파일은 `tools/match_volume.py` 의 `KEEP_16` 에 적어
  둬서 도구가 -18.4 로 되돌리지 않는다. -16 은 그냥 키우면 꼭대기(피크 -1 안팎)가 찢어져서 `tools/loud16.py`
  (키우기 → 리미터 → 잰 값 확인 반복, 꼭대기 -2 dBFS)로 만든다. 육성은 이미 한 번 인코딩한 파일을 또 키우지 않고
  업로드 원본에서 새로 만들었다(길이 차 0.1초 이하, 문단 시간표 그대로).
  **육성 `audio/*.m4a` 를 올리는 커밋 글에는 반드시 `[소리크기]` 를 적는다.** 안 적으면 `voice-clean.yml` 이 잡음 제거를 돌려
  -18.5 로 되돌린다(2026-11-01 192~196 이 실제로 그렇게 되돌아가 다시 넣었다). 올린 뒤에는 봇 커밋이 붙었는지 보고
  `ffmpeg -af ebur128` 로 다시 잰다.
- **육성 m4a 를 -16 으로 만들 때(2026-11-09)**: 육성은 64kbps 모노 48kHz 로 내는데, 낮은 비트레이트로 인코딩하면 꼭대기가 1~2dB 튀어 0 을 넘는다(실제로 192~205편이 그랬다). 반드시
  `loud16.make(원본, 결과, 기존파일, kbps=64, mono48=True, peak_max=-1.0)` 로 만들고, 만든 뒤 `ffmpeg -af ebur128=peak=sample+true` 로 꼭대기가 0 아래인지 확인한다. 이미 인코딩한 파일을 다시 줄이지 말고 업로드 원본에서 만든다.
- 사이트 밖으로 따로 주고받는 파일은 이 규칙이 아니다(사용자가 -16 을 원하면 -16 으로 만들어 준다).

## 한 편에 음성 둘 — 올린 음성과 현수 음성 (2026-09-23)

**편마다 음성을 두 개까지 둔다.** 예전에는 `audio` 한 칸뿐이라 육성을 넣으면
현수 음성을 지워야 했는데, 이제 둘 다 두고 설정에서 고른다.

| 칸 | 무엇 | 예 |
| --- | --- | --- |
| `audio` | **올린 음성**(육성 녹음) | `audio/164.m4a` |
| `tts` | **현수 음성**(Edge TTS) | `audio/164.mp3` |

- 옛 형태 `"audio": "...mp3", "tts": true` 는 2026-09-23 에 전부 `"tts": "...mp3"` 로 옮겼다.
  **`tts` 는 이제 참/거짓이 아니라 파일 경로다.**
- 뷰어는 설정 **'먼저 들을 음성'** 을 보고 고른다. 셋 중 하나다
  (`audioFirst`: `human` 녹음 / `tts` 현수 / `device` 기기 목소리).
  고른 것이 그 편에 없으면 **녹음 → 현수 → 기기** 차례로 넘어간다.
  `device` 는 파일이 아니라 폰이 그 자리에서 읽는 것이라 `audioFor()` 가 `null` 을 준다.
  그 기기에 한국어 목소리가 없으면 `device` 를 골랐어도 파일로 되돌아간다.
  기기 목소리도 문단을 짚는다. 문단을 하나씩 끊어 읽으면서 읽기 시작할 때마다
  `highlight()` 를 부르기 때문이다. 시간표(`sync.json`)가 필요한 것은 통째로 트는 파일뿐이다.
  고르는 일은 `index.html` 의 `audioFor()` 한 곳에서만 한다.
- **문단 시간표는 파일마다 다르다**(육성과 현수는 읽는 속도가 다르다).
  둘 다 가진 편은 `sync.json` 열쇠가 **파일 이름**(`164.m4a`, `164.mp3`)이다.
  하나뿐인 편은 예전처럼 번호 열쇠이고, 뷰어가 둘 다 읽는다.

육성 녹음이 새로 오면 이렇게 한다.

1. `audio/<번호>.m4a` 를 넣는다. **현수 `.mp3` 는 지우지 않는다**
   - mp3 로 받은 녹음은 현수 파일(`<번호>.mp3`)과 이름이 겹치므로
     `audio/<번호>-onair.mp3` 처럼 뒤에 말을 붙여 넣는다(2026-10-13, 173~177편).
     `.m4a` 가 아니므로 잡음 제거(`voice-clean.yml`)는 저절로 돌지 않는다 —
     필요하면 Actions 에서 손으로 돌린다.
2. 그 편의 `audio` 에 새 파일 경로를 적는다 (`tts` 는 그대로 둔다)
2-1. **소리 크기를 현수 음성에 맞춘다 — 빼먹지 말 것** (2026-10-14 사용자 요청)

   ```bash
   python tools/match_volume.py 173        # 편 번호, 번호를 안 적으면 어긋난 편 전부
   python tools/match_volume.py --check    # 재 보기만
   ```

   - 녹음마다 크기가 제각각이라 현수 음성을 듣다 육성으로 넘어가면 갑자기 작아졌다.
     **목표는 -18.4 LUFS**(현수 음성의 가운데값). 2026-10-14 에 옛 육성 51편을 모두 맞췄다.
   - 길이가 바뀌지 않으니 `sync.json` 은 그대로 둔다(도구가 0.3초 넘게 바뀌면 되돌린다).
   - 이미 맞는 편(1dB 안)은 건너뛰므로 여러 번 돌려도 소리가 상하지 않는다.
   - **올릴 때 커밋 글에 `[소리크기]` 를 적는다.** 그러면 잡음 제거(`voice-clean.yml`)가
     돌지 않는다 — 음량만 맞춘 것이지 보정할 일이 아니기 때문이다.
   - 잡음 제거(`clean_voice.py`)도 같은 -18.4 LUFS 를 쓴다. **한쪽만 바꾸면 서로 되돌린다.**
3. Actions 의 "성령사연 문단 시간표 만들기"(`build-sync.yml`) 를 돌린다 —
   육성 쪽 시간표를 파일 이름 열쇠로 만들어 붙인다

### 음성이 끊길 때 — 다시 받기와 m4a 앞정리 (2026-11-08)

"육성본이 듣다가 끊긴다"는 말을 듣고 고쳤다.

- **다시 받기**: `index.html` 의 `audioRetryOrStop()`. 받다가 오류가 나거나 15초 넘게 멈춰 있으면
  끊긴 곳 1초 앞부터 3번까지 다시 받는다(1.5·3·4.5초 뒤). 3번 다 실패해야 예전처럼 멈추거나 다음 편으로 간다.
  브라우저가 재생을 막으면(NotAllowedError) 일시정지 상태로 두어 다시 누르게 한다.
- 말씀 화면(`malsseum/index.html`, 별도 저장소 사본도)과 월명동(`stones/index.html` 의 `makeAudioRetry()`, 기본 듣기·가이드 녹음 둘 다)도 같은 방식이다.
- **m4a 앞정리**: 육성 m4a 70개 중 67개가 재생 정보(moov)를 파일 끝에 두고 있어 휴대폰이 끝을 따로 받아야 시작했다.
  `-c copy -movflags +faststart` 로 소리는 그대로 두고 앞으로 옮겼다(소리 지문 같음, 길이 같음 — 시간표 그대로).
  `match_volume.py`·`clean_voice.py`·`loud16.py` 도 m4a 를 낼 때 `+faststart` 를 붙인다.
- 같은 날 사용자 결정으로 육성 m4a 70개를 **64kbps 모노 48kHz AAC** 로 줄였다(296MB → 146MB, 길이 차 0.01초 안, 음량 그대로). 새 육성도 이 크기로 넣는다.
- 이렇게 소리를 바꾸지 않는 정리는 커밋 글에 `[파일정리]` 를 적는다. 잡음 제거(`voice-clean.yml`)가 돌지 않는다.

### 육성 잡음 제거 (2026-10-13)

`audio/*.m4a` 를 넣거나 바꿔서 main 에 올리면 Actions 의 "성령사연 육성 잡음 제거"
(`voice-clean.yml` → `tools/clean_voice.py`)가 저절로 돈다.

- DeepFilterNet(음성 전용 AI 잡음 제거, 실행 파일을 GitHub 릴리스에서 받음)으로 잡음과
  말 사이 공간 울림을 줄이고, 음량을 -18.4 LUFS 로 맞춰 **원본 자리에 바꿔 넣는다.**
  원본은 git 기록에 남는다. 말과 겹친 울림은 일부만 줄어든다.
- 길이·시간이 바뀌지 않는다(어긋남 0초 확인). 그래서 문단 시간표는 보정 전후 어느 쪽에서 만들어도 맞는다.
- 보정한 파일은 `audio/clean.json` 에 지문을 적어 두고 다시 하지 않는다. 녹음을 다시 바꿔 넣으면 다시 보정한다.
- 결과 검사(길이 ±0.5초, 조용한 구간이 원본보다 작아졌는지)에 걸리면 원본을 그대로 두고 실행을 실패로 표시한다.
- 옛 육성은 저절로 하지 않는다. 필요하면 Actions 에서 손으로 돌리고 편 번호를 적는다(예: `1 2 3`).
- 컴퓨터에서: `python tools/clean_voice.py audio/169.m4a` (ffmpeg·numpy 필요).
- 5분 30초 녹음에 약 2분 걸린다.

**말씀은 이 저장소의 `build_sync.py` 로 만들지 않는다.** 저장소가 갈라졌으므로
  `malsseum` 쪽 Actions 의 "말씀 문단 시간표 만들기" 를 쓴다.

## 저장칸 — 세 곳 하이라이트를 한데 모아 보기 (2026-10-04)

성령사연·월명동사연·말씀, 세 곳 모두 문단을 길게 눌러 칠하는 하이라이트 기능이
있었지만(편별로 그 브라우저에만 저장), 칠한 것을 한눈에 모아 보는 화면은 없었다.
그래서 `saved/index.html` 를 새로 만들었다 — 세 곳 하이라이트를 모두 읽어서
한 목록으로 보여주고, 누르면 그 편의 그 문단으로 바로 간다.

- **위치는 `/sayeon/saved/` 하나뿐이다.** 세 페이지 모두 설정 옆에
  `⭐ 저장칸` 단추를 이 주소로 연결해 둔다(절대경로라 말씀 페이지에서 눌러도 맞게 간다).
- **하이라이트 저장 키**(`localStorage`, 세 곳이 이미 쓰던 접두어 그대로):
  - 성령사연: `sayeonHl_<연도>_<편번호>`
  - 월명동사연: `wmdHl_<번호>`
  - 말씀: `malHl_<편번호>`
  각 값은 `{pi 또는 si, start, end, color}` 배열이다. 글자 자체는 저장하지 않고
  위치만 저장하므로, 저장칸 화면은 **원문을 다시 읽어서**(`SaCrypt.json(...)`)
  그 자리를 잘라내 보여준다. 필요한 자료만 그때그때 받는다
  (월명동 하이라이트가 없으면 `stones.json` 자체를 안 받는다).
- **이동은 기존 검색-이동 방식을 그대로 썼다.** `<주소>#n=편번호&y=연도&q=하이라이트한글`
  로 이동하면 그 페이지가 알아서 그 편을 펼치고 `q` 글자를 노랗게 찾아 스크롤해 준다
  (검색 결과를 누를 때 쓰던 바로 그 길). 문단으로 바로 가는 새 기능을 따로 안 만들어도 됐다.
- **말씀 이동 주소는 `/sayeon/malsseum/`이다.** 화면만 이 앱 범위 안에 두고,
  원고·음성·시간표는 `/malsseum/`에서 불러온다. 화면을 고칠 때 두 저장소의
  HTML을 함께 갱신해 오래된 화면이 남지 않도록 한다.
- 삭제 기능은 없다. 지우려면 원래 페이지에서 칠한 글자를 다시 눌러 지운다(기존 방식).

## 손볼 때 알아 둘 것

- **세 페이지는 코드가 거의 같다.** 읽어주기·목록·검색·하이라이트·N독·스와이프
  같은 기능을 고칠 때는 **세 파일 모두** 고쳤는지 확인한다.
  (`stones/index.html` 만 디자인 계열이 달라 CSS 이름이 다르다.)

- **JSON 은 `json.dumps(data, ensure_ascii=False, indent=1)` 형식이고 끝에
  줄바꿈이 없다.** 파이썬으로 고쳐 쓸 때 이대로 맞춰야 diff 가 한 줄만 바뀐다.

  ```python
  io.open(path, 'w', encoding='utf-8', newline='').write(
      json.dumps(data, ensure_ascii=False, indent=1))
  ```

- **localStorage 키는 페이지마다 접두어가 다르다.** 같은 도메인이라 저장소를
  공유하므로 섞이면 안 된다.
  성령사연 `sayeon*`, 월명동 `wmd*`, 말씀 `mal*`.
  **설정은 `settings.js` 한 파일에 있다.** 설정 화면(모달)도 저장도 거기 하나뿐이고,
  세 페이지는 바뀐 값을 받아 제 화면에 입히기만 한다:

  ```js
  SaSettings.onChange(function (c) { cfg = c; applyCfg(); });
  SaSettings.init({ unit: '편' });      // 월명동은 '항목'
  설정단추.onclick = SaSettings.open;
  ```

  **설정 항목을 더하거나 고칠 일은 `settings.js` 에서만 한다.** 페이지마다
  따로 두었다가 한 곳에만 항목이 생기는 일이 있었다(반복듣기가 그랬다).
  월명동은 카드·인용·테두리 색을 고른 글자색·배경색에서 뽑아 쓴다
  (`SaSettings.mix`, `SaSettings.isLight`).
  값은 `siteSettings` 하나로 세 페이지가 같이 쓴다.
  **기기 목소리 고르기는 설정의 '읽어 주는 목소리' 칸에 있다**(2026-09-20 에 되살렸다).
  음성 파일이 있는 편은 그 파일을 틀고, 없는 편만 기기가 읽는다
  — 지금은 2025 성령사연 225편과 월명동 52편이 그렇다.

  - **생김새는 막대 하나**다. 고른 것만 보이다가 누르면 목록이 펼쳐진다(`.sa-bar`/`.sa-list`).
    목소리가 여덟 개씩 되면 낱개 단추로 늘어놓을 때 설정 화면을 다 먹기 때문이다.
    목록은 320px 까지만 보이고 그 뒤는 스크롤한다. 고르면 저절로 접힌다.
  - 목록은 `speechSynthesis.getVoices()` 가 내주는 한국어 목소리 **그대로**다.
    몇 개가 뜨는지는 기기마다 다르고 우리가 늘릴 수 없다. 앱(문피아 같은)은 시스템
    TTS 를 직접 불러서 더 많이 보이기도 한다.
  - 같은 이름이 두 번 나오는 기기가 많다. 기기 내장용과 네트워크용이 갈라져 있어서다.
    `localService === false` 면 뒤에 '(네트워크)' 를 붙이고, 그래도 겹치면 번호를 붙인다.
  - **`settings.js` 를 고쳤으면 세 페이지의 `settings.js?v=숫자` 를 같이 올린다.**
    안 올리면 폰에 옛 파일이 남아 고친 것이 안 보인다(막대로 바꿨는데 낱개 단추가
    그대로 보이는 일이 있었다). 자료 파일과 달리 스크립트는 시각을 못 붙인다
    — 매번 새로 받으면 느려지기 때문이다.
  - **고르는 일은 `settings.js` 의 `pickVoice()` 한 곳에서만 한다.**
    세 페이지는 `SaSettings.pickVoice()` 를 부르기만 한다. 페이지마다 따로 두지 말 것.
  - 목록은 브라우저가 늦게 채우기도 해서 `voiceschanged` 때 다시 그린다.
  - 고른 값(`voice`)은 voiceURI 다. **다른 기기에는 없는 이름일 수 있으므로**
    없으면 말없이 '기기가 고름' 으로 되돌아간다(`siteSettings` 를 두 대가 같이 쓴다).

- **음성 파일은 GitHub 이 한 개 100MB 를 넘으면 아예 안 받는다.**
  말씀 녹음은 원본이 커서 48kbps 모노로 변환해 넣는다.

  ```bash
  ffmpeg -i 원본.mp3 -vn -ac 1 -ar 44100 -b:a 48k audio/0802.mp3
  ```

- **재생에 맞춰 문단을 짚어 준다.** `audio/sync.json` 에 편별로 "문단이 몇 초에
  시작하는지"가 들어 있다. 녹음을 받아쓴 뒤 원고에 맞춰 붙여 만든 것이다.
  **음성을 새로 넣었으면 그 편만 다시 만들면 된다**(이미 있는 편은 건너뛴다):

  ```bash
  python -m pip install faster-whisper   # 처음 한 번만
  cd tools
  python build_sync.py base
  ```

  base 모델로 약 7~9배속이라 2시간 분량이 15분쯤 걸린다.
  받아쓴 중간 결과는 `.seg_cache/` 에 남아 다시 돌려도 아낀다(저장소에는 안 올린다).

- **녹음이 원고와 안 맞으면 정렬이 실패한다.** 실제로 그렇게 해서 `audio/152.m4a` 가
  152편이 아니라 153편 낭독이었음을 찾아냈다. 정렬 실패는 대개 파일이 잘못 들어간 신호다.

- **원고와 사진은 잠겨 있다.** 저장소가 공개라, 예전에는 주소만 알면
  암호창을 거치지 않고 `sayeon.json` 을 그대로 받아 볼 수 있었다.
  이제 `.enc` 만 올라간다:

  | 잠긴 것 | 안 잠근 것 |
  | --- | --- |
  | `sayeon.json.enc`, `sayeon2025.json.enc` | 음성 (`audio/*.mp3`, `*.m4a`) |
  | `malsseum/malsseum.json.enc` | 문단 시간표 (`*/sync.json`) — 숫자뿐이다 |
  | `stones/stones.json.enc`, `stones/img/*.enc` | 화면 코드(HTML·JS) |

  - 브라우저는 `crypt.js`, 도구는 `tools/crypt.py` 로 푼다. 방식은 같다
    (PBKDF2-SHA256 20만 번 → AES-GCM, 소금과 반복수는 `crypt.json`).
  - **암호는 어디에도 적혀 있지 않다.** 맞는지는 `check.enc` 가 풀리는지로 가린다.
  - **기기에는 암호가 아니라 열쇠만 둔다.** `crypt.js` 가 IndexedDB(`sayeonKey`)에 꺼낼 수 없는 `CryptoKey` 를 두고 `resume()` 때 `check.enc` 로 확인한다(예전 `localStorage.sayeonPass` 는 옮긴 뒤 지운다). 암호를 다시 `localStorage` 에 두지 말 것.
  - **기기에 저장된 하이라이트는 `cleanHighlights` 를 거쳐서만 쓴다.** 속성에 그대로 붙으므로 새 화면을 만들 때도 같은 규칙을 지킨다.
  - **도구를 돌릴 때는 환경변수 `SAYEON_PASS` 에 암호를 넣어야 한다.**
    깃허브 일꾼은 저장소 비밀값(Settings → Secrets → Actions → `SAYEON_PASS`)에서 받는다.
    이것이 없으면 원고를 못 열어 자동 게시가 멈춘다.
  - 잠그기 전 파일은 `.gitignore` 에 넣어 두었다. 실수로 올리지 않게 하기 위함이다.
  - 처음 잠글 때만 `SAYEON_PASS=암호 python encrypt_content.py` 를 돌렸다.
    그 뒤로는 도구들이 잠근 채로 읽고 쓴다.
  - **암호는 짧을수록 약하다.** 네 자리는 만 가지뿐이라 마음먹으면 한 시간 안에
    다 넣어 볼 수 있다. 길게 바꾸려면 새 암호로 `encrypt_content.py` 를 다시 돌리고
    저장소 비밀값도 같이 바꾼다.

- **자료 파일은 캐시를 우회해서 받는다.** `sayeon.json`·`sync.json` 같은 자료는
  주소 뒤에 `?v=시각` 을 붙여 받는다. 안 붙이면 새 편을 올려도 폰에 옛것이 남아
  "목록엔 뜨는데 스크롤은 안 따라가는" 일이 생긴다.

- **검색은 세 카테고리를 한 번에 찾는다.** 각 페이지가 다른 카테고리의 JSON 을
  그때그때 받아서 찾으므로, 사연을 더 넣어도 검색 쪽은 손댈 것이 없다.
  월명동도 `stones/stones.json` 원본을 그대로 받아 쓴다. 따로 만들어 둘
  검색용 파일은 없다.

- **성령사연·성령말씀 글 맨 아래 사진(2026-10-28, 195편 붓글씨 두 장).** 편 항목에
  `"images": ["img/195-1.jpg", "img/195-2.jpg"]` 를 넣으면 `index.html` 의 `render()` 가 글
  맨 아래(`.pics`)에 붙인다. 사진 파일은 잠가서 `img/195-1.jpg.enc` 로 올린다
  (`crypt.seal(바이트)`, 월명동 `stones/img/*.enc` 와 같은 방식). 경로는 `img/<이름>.jpg`
  꼴만 받는다. 글은 `work-upload` 로 먼저 올리고, 게시가 끝난 뒤 `images` 를 로컬에서 넣어
  `sayeon.json.enc` 를 다시 잠가 올린다(작업표는 `images` 를 받지 않는다).

- **월명동은 글과 사진을 파일로 나눠 두었다.** `stones/index.html` 은 화면 코드만
  가진 80KB 짜리 평범한 파일이고, 이야기는 `stones/stones.json`(200KB),
  사진은 `stones/img/<번호>-<순서>.jpg`(75장, 7.8MB)에 있다.
  페이지는 열릴 때 `stones.json` 을 받아 `bootStones(DATA)` 를 부른다.
  화면 코드 전체가 그 함수 안에 들어 있으니, 손볼 때 함수 밖으로 빼지 말 것.

  예전에는 사진까지 HTML 한 줄에 base64 로 박혀 있어 파일이 10.7MB 였다.
  그러다 2026-09-12 에 도구가 파일을 읽다 잘린 채 덮어써서 52편과 사진 75장이
  통째로 날아갔다(`2e88594` 로 되돌림). **큰 파일은 통째로 다시 쓰지 말고
  부분만 고칠 것.** 월명동을 고친 뒤에는 항상 이렇게 확인한다:

  ```python
  import io, json
  d = json.load(io.open('stones/stones.json', encoding='utf-8'))
  print(len(d), sum(len(e.get('images', [])) for e in d))   # 52  75
  ```

- **다른 카테고리 검색 결과로 넘어갈 때**는 주소 뒤에 `#n=편번호` 를 붙인다
  (성령사연은 해가 둘이라 `#n=220&y=2025`). 각 페이지가 자료를 다 읽은 뒤
  그 번호를 찾아 펼친다.

- **HTML 을 파이썬으로 고칠 때는 끝나고 문법 검사를 하자.** 따옴표 안에 줄바꿈이
  들어가 페이지 전체가 죽은 적이 있다.

  ```bash
  python -c "import re,io;s=re.findall(r'<script>(.*?)</script>',io.open('index.html',encoding='utf-8').read(),re.S)[0];io.open('chk.js','w',encoding='utf-8').write(s)" && node --check chk.js
  ```

- **암호**는 세 페이지 모두 저장소 비밀값 `SAYEON_PASS` (브라우저 안에서만 막는 것이라 진짜 보안은
  아니다). 성령사연과 말씀은 잠금 상태를 같이 쓰고(`sayeon_unlocked`),
  월명동은 따로 쓴다(`wmdUnlocked`).

- **듣기 기본값**: 속도 90%, 자동 이어듣기는 **역순(이전 편)** 이 기본이다.
  설정에서 이전편/다음편/현재편만 중에 고른다. 편이 바뀔 때 1초 쉬었다 시작한다.

- 원고가 한글(.hwp) 파일로 오면 본문만 뽑아 JSON 으로 옮긴다.
  HWP 5.0 은 OLE 복합 문서라 `olefile` 로 `BodyText/SectionN` 을 풀어
  읽으면 된다(문단 텍스트는 태그 67, UTF-16LE).

## Melo 음성 (현수 서버가 막혔을 때, 2026-10-13)

Actions 의 **성령사연 Melo 음성 게시**(`melo-publish.yml`)에 편 번호(여러 편은 공백)를 넣고 돌리면 `tools/publish_melo.py` 가 MeloTTS 여자 목소리로 `audio/<번호>-melo.mp3` 를 만들어 `tts` 에 연결하고 시간표까지 넣는다(약 8~10분).
- 줄마다 따로 읽고 줄·문단 사이에 쉼을 넣는다(`LINE_GAP`·`COMMA_GAP`·`PARA_GAP`). 줄을 이어 읽으면 쉼이 없어 빠르게 들린다.
- 이미 Melo 음성이 있는 편을 다시 만들려면 `replace` 를 켠다. 새 파일 이름(`-melo2`, `-melo3` …)으로 바뀌고 옛 파일은 지운다.
- `tts` 가 연결되면 매일 도는 현수 자동 재시도는 그 편을 건너뛴다. 현수로 바꾸려면 `tts` 연결을 지우고 다시 만든다.

## AI 챗봇의 고민·말씀 질문 통합 (2026-10-14)

`ai-lab.mjs` `sendQuestion`: 일반 질문(날짜 지정·전체 정리·후속 질문이 아닌 것, '원문 검색만'이 아닌 것)은 서버 `keywords` 행동(`analyzeViaServer`)으로 AI 가 먼저 질문을 파악한다. `kind==='worry'` 면 `counselQuestion` 요청문(위로·조언)과 상담 모양 화면(`showCounselAnswer`), 아니면 질문 그대로. 찾기·요청문·위험한 말은 `ai-counsel-core.mjs` 에 있고 고민 상담 페이지와 같이 쓴다.
- 서버가 `keywords` 를 모르거나 분석이 실패하면(400 등) 예전 방식으로 계속하고, 401·403·429 는 멈춘다. 분석과 답 생성 사이에 서버 호출 간격 10초(`GAP_MS`)를 채운다.
- **대화를 이어 간다**: 이어 말하는 말(`isContinuation`)이나 AI 가 `followup` 으로 가린 글은 앞 답의 근거 그대로, 앞 대화(`history`, 서버에 맥락으로만 전달)와 함께 답한다. 앞 답이 상담이면 `counselFollowUp`. 새 질문에는 앞 대화를 섞지 않는다. `history` 규칙은 `admin/ai-core.mjs` 의 `cleanHistory`(서버·브라우저 공통).
- 위험한 말(`CRISIS`)은 AI 호출 전에 109·119·112 안내를 남긴다. 지우지 말 것.
- **고민 답은 소제목 없이 하나의 글로 보인다**(서버 모양은 그대로, 화면이 소제목·항목명을 숨긴다). 말투는 지침 파일로 정한다.
- **고민 답의 지침은 `counsel-guide.txt`**(330글자 이내, 서버 배포 필요 없음). 질문이 600글자 제한이라 지침이 길면 고민 글이 잘린다. 고쳤으면 시험 `tests/ai-counsel.test.mjs`(파일과 `DEFAULT_GUIDE` 가 같아야 통과)도 함께 맞춘다.
- 서버(`ai-core.mjs`·`handler.mjs`)를 고치면 `python tools/build_admin_ai.py` 후 Supabase 에 다시 배포한다.
- 시험: `tests/ai-chat-counsel.test.mjs`(가짜 환경으로 챗봇 흐름), `tests/ai-counsel.test.mjs`(서버). 이 가짜 환경은 `ai-lab.mjs` 를 읽어 import 줄을 뺀 채 돌리므로, 새 import 를 더하면 시험 환경에도 같은 이름을 넣어 준다.

## 고민 상담 페이지 (2026-10-14)

`/sayeon/counsel.html`(`counsel.mjs`). 고민을 쓰면 올린 말씀 안에서만 찾아 **위로와 조언**으로 답하고 원문은 '📖 원문 보기' 단추 뒤에 둔다. 설정 맨 아래 '고민 상담' 단추로 들어간다.
- **AI 챗봇(`ai-lab`)의 길을 그대로 쓴다**: 같은 Google 로그인·가입 승인·서버 함수·원문 인용 검사·하루 한도. 서버는 안 바꿨다. 질문 앞에 위로·조언 지시를 붙여(`counselQuestion`) 모양을 정한다. 서버에 전용 지침(mode)을 따로 두려면 `supabase/functions/admin-ai/index.ts` 를 고치고 Supabase 에 다시 배포해야 한다(사용자 몫).
- **찾기는 AI 가 고민의 뜻을 분석해 낱말을 만든다**(서버 `keywords` 행동, `analyzeWorry`). 그 낱말로 올린 말씀에서 여러 번 찾아 합친다(`findEvidence`). 질문 하나에 AI 2회·10초 이상(서버 호출 간격 규칙). 서버가 `keywords` 를 모르거나(배포 전) 분석이 실패하면 `THEMES`(고민 말 → 말씀 쪽 낱말 표)로 대신한다. **`ai-core.mjs`·`handler.mjs` 를 고치면 `python tools/build_admin_ai.py` 로 `index.ts` 를 다시 만들고 Supabase 에 다시 배포해야 서버에 반영된다.**
- 자살·자해 같은 말(`CRISIS`)은 AI 를 부르지 않고 109·119·112 안내를 먼저 보인다. 이 문구를 지우지 말 것.
- 대화는 저장하지 않는다. 로그인은 `ai-lab.html`(Supabase 에 등록된 돌아오는 주소)로 돌아온다.
- 시험: 로컬 사본(시험용 암호·가짜 로그인·가짜 서버)에서 헤드리스 크롬으로 확인한다. 실제 답의 품질은 승인된 계정으로 직접 봐야 한다.

## 안드로이드 앱 (APK, 2026-10-13)

사용자 요청. 크롬은 폰의 **기본 음성 엔진** 목소리만 내줘서(삼성 폰이면 한국어 1개) 구글 목소리를 고를 수 없다.
그래서 사이트를 그대로 띄우는 앱(껍데기)을 만들고, 앱 안에서만 폰에 깔린 **모든 엔진**의 한국어 목소리를 내준다.
웹(PWA)과 앱은 **둘 다** 쓴다. 코드는 사이트 하나이고, 앱은 선택이다.

| 파일 | 하는 일 |
| --- | --- |
| `android/` | 앱 프로젝트(Java, 라이브러리 없음). 주소 `https://patrickdfg.github.io/sayeon/` 를 WebView 로 연다 |
| `android/.../TtsBridge.java` | 폰의 음성 엔진을 모두 열어 한국어 목소리 목록을 만들고, 읽기·멈추기를 한다. 사이트에는 `SayeonApp` 으로 보인다 |
| `app-tts.js` | **앱 안에서만** `speechSynthesis`·`SpeechSynthesisUtterance` 를 가짜로 바꿔 끼운다. 세 페이지·`settings.js` 는 앱인지 몰라도 된다 |
| `.github/workflows/android-build.yml` | `android/` 를 고치면 APK 를 만든다 |
| `android/sayeon.keystore.enc` | 서명 열쇠(암호로 잠근 것). 풀 암호는 저장소 비밀값 `ANDROID_KEY_PASS` |

- **업데이트**: 글·소리·기능은 사이트에 올리면 앱에도 바로 반영된다(앱이 사이트를 그대로 연다). 앱을 다시 깔 일은 `android/` 를 바꿀 때뿐이다.
- **받는 곳**: `https://patrickdfg.github.io/sayeon/app/sayeon.apk`. `ANDROID_KEY_PASS` 가 있을 때만 서명해서 이 자리에 올린다. 없으면 시험용 APK 를 Actions 결과물로만 남기고 배포하지 않는다.
- **서명 열쇠를 잃지 말 것**. 열쇠가 바뀌면 이미 깐 앱 위에 덮어 설치가 안 된다(지우고 다시 깔아야 한다). `sayeon.keystore.enc` 는 저장소에 있고 암호 `ANDROID_KEY_PASS` 는 따로 적어 둔다.
- **앱 안에서는 새 사연 알림(웹 푸시)이 안 된다**. WebView 는 푸시를 못 받는다. 설정 화면이 그렇게 안내하고, 알림은 크롬으로 설치한 앱에서 받는다.
- 목소리 이름은 `엔진 + 이름표`(예: `Google ISM`)다. 성별은 이름만으로 알 수 없어 적지 않는다. 기기 안에 든 것이 앞, `(네트워크)` 가 뒤. 기본값은 구글 것을 먼저 쓴다(`settings.js` `pickVoice`).
- `settings.js` 를 고치면 세 페이지의 `?v=` 를 올리고 말씀 저장소 사본도 맞춘다. `app-tts.js` 를 고치면 `app-tts.js?v=` 도 올린다.
- 시험: `node --test tests/app-tts.test.mjs`. 앱 연결을 흉내 낸 것이라, 실제 폰 동작은 설치해서 확인한다.

## 듣기 플레이어 시트 (성령말씀, 2026-10-13)

`index.html`(성령사연·성령말씀 한 파일)에서 듣는 중에 글을 톡 누르면 아래에서 플레이어(`#psheet`)가 올라온다(듣기 단추는 창을 열지 않는다). 문단 글·재생 막대·이전/다음 편·뒤로/앞으로·재생·읽기 속도·기기 목소리·타이머와, 그 편에 있는 음성만 고르는 단추(🎙️ 육성본 / 🤖 녹음본 / 📱 TTS)가 있다.
2026-10-15 월명동(`stones/`)과 말씀(`malsseum/`)에도 같은 시트를 적용했다. 말씀은 동일한 재생 상태 함수를, 월명동은 기존 readSession/readQueue/recordedPlayer를 어댑터로 사용한다. 두 말씀 HTML은 함께 갱신한다. 테스트는 `tests/player-sheet.e2e.cjs`다.

- 2026-10-27: 시트의 제목(`.ps-title`)·문단 글(`.ps-text`)·문단 위치(`.ps-pos`)는 CSS 로 숨겼다(사용자 요청). 노드와 JS 쓰기는 그대로 둔다 — 지우면 터치 처리·`psShowPara` 가 깨질 수 있다.
- 시트 코드는 `index.html` 의 `/* ===== 듣기 플레이어 시트 =====` 한 곳에 있다. 재생 막대(`#seekWrap`)는 시트 안으로 옮겼고 id 는 그대로다.
- `sourceKey(s)`: 지금 편이 어느 음성으로 나오는지(`human`/`tts`/`device`). `availableSources(s)`: 있는 것만. 고르면 `SaSettings` 의 `audioFirst` 로 저장된다.
- **듣기 단추는 창을 열지 않는다**: 멈춰 있으면 듣기(`startSpeak(true)`), 듣는 중이면 '■ 정지'(`stopSpeak()`). **창은 듣는 중에 글(`#wrap`)을 톡 누르면 열린다**(칠한 글자·단추·링크·글자 선택 중은 제외). **⌄ 내리기(`hideSheet()`)는 창만 아래로 숨기고 재생은 계속**된다(손잡이·제목·글을 아래로 밀어도 같다).
- **일시정지는 `pausePlay()` → `stopSpeak(true)`**: 시트가 열려 있든 닫혀 있든 `resumeAt` 에 자리를 적고 멈춘다. `startSpeak(true)` 가 이어 듣는다. 그냥 `stopSpeak()`(편 바뀜·끝까지 들음)는 창을 닫고 `resumeAt`·타이머를 지운다(`closeSheetUi()`).
- 기기 목소리 문단 읽기에는 세대 표 `speakGen` 이 있다. 멈추거나 건너뛴 발화가 뒤늦게 알려 와도 무시한다. 읽는 흐름을 바꿀 때는 `speakGen++` 후 `synth.cancel(); speakNext()` 를 쓴다.
- 읽기속도 칸은 육성본·녹음본·TTS 모두에서 보인다(2026-10-19 사용자 선택). 육성본은 **따로 기억하는 녹음 속도 `recRate`**(기본 100%)를, 녹음본(현수 파일)·TTS 는 `rate`(기본 90%)를 바꾼다(`fileRate`, `psRate`). 하나로 합치면 기본 90% 가 녹음에 그대로 적용돼 느려진다. 소리 높낮이는 그대로 유지된다.
- 타이머 옆 **재생 방식 단추**(`#psMode`)는 설정 '읽기'의 `autoMode` 를 반복듣기(`repeat`) → 반복없음(`off`) → 연속재생(`next`) → 역순재생(`prev`) 순서로 돌린다(`PS_MODES`).
- 시트를 고칠 때는 로컬 사본(시험용 암호로 다시 잠근 자료와 짧은 wav)에서 헤드리스 크롬으로 칩·일시정지·건너뛰기·속도·목소리·타이머를 확인한다. 미디어 탐색에는 Range 요청을 받는 서버가 필요하다(`python -m http.server` 는 안 된다).

## 말씀 화자별 인용 색상 — 필수 유지 규칙 (2026-10-04)
말씀 등록·가져오기·교체 또는 화면 변경 전에 [docs/SPEAKER_COLORS.md](docs/SPEAKER_COLORS.md)를 읽는다.
하나님(금색)·성령님(초록)·성자(분홍)·선생님(보라)·예수님(파랑)의 인용 색과 범례를 유지한다.
기존 문단의 p/sp 정보를 삭제하지 않는다. 새 원고는 화자 인용 누락을 검토한다.
뷰어의 inferSpeaker/speakerRanges/renderParagraph/buildLegend와 sp-* CSS를 함께 확인한다.
수동 하이라이트 우선, 원래 줄바꿈·글자 위치 유지, 두 말씀 HTML 동일 반영을 지킨다.
문법 검사·화자별 색상 검증·두 저장소 배포 확인 후 UPDATE_HISTORY.md에 기록한다.

## AI 챗봇 — 비밀번호 입장 승인 (2026-10-05)
사용자가 `/sayeon/ai-lab.html`로 이동하고 세 화면의 설정 맨 아래에 AI 챗봇 버튼을 추가하도록 명시적으로 승인했다.
기존 admin 전용 결정은 이번 비밀번호 입장 기능에 한해 변경된다. [docs/ADMIN_AI_TEST.md](docs/ADMIN_AI_TEST.md)를 읽는다.
입장 비밀번호는 Supabase Secret AI_LAB_PASSWORD에만 저장하며 공개 코드·문서·브라우저 저장소에는 넣지 않는다.
서버는 매 요청의 공유 비밀번호를 확인하거나 기존 관리자 권한 RPC를 검사한다. 화면 잠금만으로 권한을 승인하지 않는다.
키 서버 보관·무료 호출 제한·실제 인용 검증을 유지한다. 원고·음성·뷰어 경로는 바꾸지 않는다.

## AI 챗봇 — Google 가입·관리자 승인 (2026-10-06)
사용자가 Google로 회원가입하고 관리자가 승인하는 방식으로 변경하도록 승인했다. 승인된 Google 계정으로 입장하며 챗봇 공유 비밀번호만으로 접근하지 않는다. 기존 비밀번호/API Secret은 삭제하지 않는다. 원고 암호는 별도로 유지한다. 서버 JWT의 Google 계정 확인과 DB의 현재 승인 상태, 개인 대화 RLS를 함께 검사한다. 관리자 권한은 기존 analytics_admin_emails 기준이며 일반 회원 승인이 관리자 권한을 부여하지 않는다. 상세는 docs/ADMIN_AI_TEST.md의 최신 기록과 supabase/ai-chat-membership.sql을 따른다.
