# ChatGPT Work 원고함

**2027년 글은 여기가 아니라 `patrickdfg/sayeon2027` 의 `work-upload/` 에 올린다.** 방법은 그 저장소의 `AGENTS.md` 에 있다.

모바일 ChatGPT의 **Work**에서 이 저장소를 연 뒤 원고 파일을 첨부하고 아래처럼
요청한다.

> AGENTS.md를 읽고 첨부한 성령사연 원고로 작업표를 만들고,
> `tools/inbox_crypt.py` 로 잠근 `work-upload/<편번호>.json.enc` 만 main에 커밋·푸시해 줘. 원고의 빈 줄은 문단 경계로 보존해 줘.

저장소가 공개라 평문 작업표를 올리면 지운 뒤에도 git 기록에 남는다. 작업표는 저장소
바깥에 만들어 아래처럼 잠근 것만 올린다(암호 필요 없음). 못 돌리는 환경이면
`/sayeon/upload/` 앱으로 올린다(앱은 저절로 잠근다).

```
python tools/inbox_crypt.py <임시>/162.json work-upload/162.json.enc
```

Work가 작업표 하나를 올리면 GitHub Actions가 자동으로 다음을 처리한다.

1. `sayeon.json`에 새 편 추가
2. 음성 MP3 생성 — 1순위 Gemini 3.8 Flash-Lite TTS(`ko-kr-storyteller-1`), 안 되면 현수(edge-tts)
3. 읽는 문단을 표시할 `audio/sync.json` 생성
4. 생성 결과를 main에 커밋
5. GitHub Pages 재배포

작업표 형식은 다음과 같다. `content` 대신 문단별 배열인 `paragraphs`를 넣어도 된다.

```json
{
  "category": "sayeon",
  "year": 2026,
  "no": 162,
  "title": "성령 사연 162",
  "content": "첫 문단 첫 줄\n첫 문단 둘째 줄\n\n둘째 문단"
}
```

이미 있는 편을 의도적으로 교체할 때만 `"replace": true`를 추가한다. 현재 자동
파이프라인은 2026년 성령사연을 지원한다. 말씀과 월명동은 기존 자료 구조와 이미지
처리가 서로 달라 별도 작업표 형식으로 확장한다.

## 암호와 열쇠

원고는 잠겨서(`sayeon.json.enc`) 올라간다. GitHub Actions 가 이것을 열려면
저장소 비밀값 `SAYEON_PASS` 가 있어야 한다
(Settings → Secrets and variables → Actions → New repository secret).
이 값이 없으면 자동 게시가 "암호를 찾지 못했습니다" 로 멈춘다.

1순위 음성(Gemini 3.8 Flash-Lite TTS)를 쓰려면 저장소 비밀값 `GEMINI_API_KEY` 도 넣는다.
없거나 거절(401·403·429·5xx)·시간 초과면 자동으로 현수(edge-tts)로 만들어진다.
웹앱(브라우저)에서 Gemini TTS 를 실시간으로 부르지 않는다 — 게시할 때 미리 만든 MP3 와 `audio/sync.json` 따라읽기로만 쓴다.
