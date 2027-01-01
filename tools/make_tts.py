# -*- coding: utf-8 -*-
"""아직 음성이 없는 편을 컴퓨터 목소리(TTS)로 읽어 mp3 로 만들고 원고에 연결한다.

음성 우선순위 (2026-12-25 확정):
  1순위  Gemini 3.8 Flash-Lite TTS — 모델 gemini-3.8-flash-lite-tts, 목소리 ko-kr-storyteller-1.
         환경변수 GEMINI_API_KEY 로만 부르고 키는 어디에도 적지 않는다. 무료 등급 하루 요청 제한을 지키려고
         **편당 한 번만** 요청한다. 응답에 문장 시각이 없으므로 받아쓰기(faster-whisper)+align 으로 문단 시간표를 만든다.
  2순위  기존 현수(edge-tts, ko-KR-HyunsuMultilingualNeural) — 키가 없거나 Gemini 가 거절(401·403·429·5xx)·
         시간초과·응답 이상이면 바로 이 길로 넘어간다(문장 경계를 그대로 받아 시간표를 만든다).
  3순위  둘 다 실패하면 예외를 올린다(자동 게시는 글이 먼저 올라가고 음성만 다시 시도한다).

육성 녹음이 오기 전까지 임시로 쓰는 음성이다. 나중에 녹음이 오면 같은 번호로
파일만 바꿔 끼우고 sync 를 다시 만들면 된다.

쓰는 법 (tools/ 에서 실행):
    python -m pip install edge-tts faster-whisper "av<19"   # 처음 한 번만
    python make_tts.py 159               # 한 편
    python make_tts.py 159 161 162       # 여러 편
    python make_tts.py --all             # 음성 없는 편 전부
    python make_tts.py --all --limit 40  # 그중 앞에서 40 편만
    문단 시간표도 동시에 생성한다. 육성 녹음만 build_sync.py로 맞춘다.

육성 녹음과 같이 제목("성령 사연 159")을 먼저 읽고 본문으로 들어간다.
뷰어는 audio 가 있는 편의 제목을 따로 읽지 않기 때문이다.
"""
import asyncio
import base64
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

import crypt
import edge_tts
import imageio_ffmpeg
from mutagen.mp3 import MP3

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAYEON = os.path.join(REPO, 'sayeon.json')   # 실제 파일은 sayeon.json.enc (잠겨 있다)
SYNC = os.path.join(REPO, 'audio', 'sync.json')
VOICE = 'ko-KR-HyunsuMultilingualNeural'     # 현수(남자). 선희(여자)는 ko-KR-SunHiNeural

# 1순위 Gemini 3.8 Flash-Lite TTS (2026-12-25 사용자 확정, '5-B')
GEMINI_MODEL = 'gemini-3.8-flash-lite-tts'
GEMINI_VOICE = 'ko-kr-storyteller-1'
GEMINI_STYLE = '차분하고 따뜻한 목소리로 천천히, 서두르지 않고, 문장 끝에서 숨을 고르고 문단이 바뀔 때는 길게 쉬어 가며 또박또박 낭독'
# 읽는 속도와 쉼을 육성에 맞춘다(2027-01-01 사용자 요청). 소리를 많이 늘리면 테이프가 늘어진 것처럼 들려서(0.8배로 겪음)
# 길이는 살짝만 늘리고, 나머지는 문장·문단 사이 쉼을 넓혀 맞춘다(tools/pauses.py).
# 앱이 녹음본을 기본 90% 로 한 번 더 늦춰 트는 것까지 생각한 값이다.
GEMINI_PACE = 3.8            # 초당 글자(공백·문장부호 제외). 이보다 빠를 때만 늦춘다
GEMINI_TEMPO_MIN = 0.92      # 이보다 더 늘리지 않는다
# 음색을 육성에 가깝게 한다(2027-01-01 사용자 요청: 까랑까랑한 소리를 부드럽게, 더 따뜻하게).
# 육성보다 튀던 2600Hz 둘레를 살짝 낮추고 280Hz 둘레(따뜻함)를 올린다. 5500Hz 위(또렷함)는 조금 올린다.
# 처음에 -3.7dB 로 깎고 높은 소리까지 낮췄더니 먹먹하다고 하셔서 절반으로 줄였다.
GEMINI_TONE = ('equalizer=f=280:t=o:w=1.5:g=2.3,equalizer=f=2600:t=o:w=1.5:g=-1.8,'
               'highshelf=f=5500:g=1.5')
GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
GEMINI_TIMEOUT = 600          # 한 편을 통째로 읽으므로 넉넉히 준다(초)
WHISPER_SIZE = 'base'         # Gemini 응답에는 문장 시각이 없어 받아쓰기로 문단 시간표를 만든다


def lines_of(p):
    """문단은 ["줄", ...] 또는 {p:[...]}, {h:"소제목"} 세 가지 꼴이다."""
    if isinstance(p, dict):
        if 'p' in p:
            return p['p']
        if 'h' in p:
            return [p['h']]
        return []
    return p if isinstance(p, list) else []


def build_text(e):
    parts = [e['title']]
    paragraph_indexes = []
    for p in e.get('paragraphs', []):
        spoken_lines = []
        for line in lines_of(p):
            line = line.strip().replace('왜?', '왜냐하면,')
            # 화면 원문은 그대로 두고, 음성에서만 줄 끝의 쉼을 조금 늘린다.
            # 이미 문장부호가 있으면 중복해서 붙이지 않는다.
            if line and line[-1] not in '.!?…。,”’)]}〉》':
                line += '.'
            if line:
                spoken_lines.append(line)
        body = '\n'.join(spoken_lines)
        if body:
            paragraph_indexes.append(len(parts))
            parts.append(body)
    # 문단 사이 빈 줄 — 읽을 때 잠깐 쉰다
    text = '\n\n'.join(parts)
    starts = []
    offset = 0
    for index, part in enumerate(parts):
        if index in paragraph_indexes:
            starts.append(offset)
        offset += len(part) + 2
    return text, starts


async def synthesize_part(text, out, pitch='+0Hz', rate='+0%'):
    """한 구간의 음성과 문장 경계를 만든다."""
    boundaries = []
    cursor = 0
    with open(out, 'wb') as audio:
        communicate = edge_tts.Communicate(
            text, VOICE, pitch=pitch, rate=rate,
            boundary='SentenceBoundary')
        async for chunk in communicate.stream():
            if chunk['type'] == 'audio':
                audio.write(chunk['data'])
            elif chunk['type'] == 'SentenceBoundary':
                body = chunk.get('text', '')
                pos = text.find(body, cursor)
                if pos < 0:
                    pos = cursor
                boundaries.append((pos, chunk['offset'] / 10_000_000))
                cursor = pos + len(body)
    return boundaries


def audio_duration(path):
    """mp3의 실제 재생 시간을 초 단위로 구한다."""
    return float(MP3(path).info.length)


def gemini_key():
    """GEMINI_API_KEY 는 환경변수에서만 읽는다. 코드·커밋·로그·파일에 적지 않는다."""
    return (os.environ.get('GEMINI_API_KEY') or '').strip()


def _ffmpeg():
    return imageio_ffmpeg.get_ffmpeg_exe()


def gemini_audio(text, key):
    """Gemini 3.8 Flash-Lite TTS 에 편 전체를 한 번만 요청해 소리 바이트(WAV)를 받는다.

    무료 등급 하루 요청 제한(프로젝트에 따라 ~10회)을 지키려고 재시도하지 않는다.
    실패는 그대로 예외로 올리고, 부르는 쪽에서 기존 현수(edge-tts)로 넘어간다.
    """
    body = {
        'model': GEMINI_MODEL,
        'input': [{
            'type': 'user_input',
            'content': [{
                'type': 'text',
                'text': text,
                'annotations': [{'type': 'speech_metadata', 'style': GEMINI_STYLE}],
            }],
        }],
        'response_format': {'type': 'audio'},
        'generation_config': {'speech_config': [{'voice': GEMINI_VOICE}]},
    }
    request = urllib.request.Request(
        GEMINI_URL,
        data=json.dumps(body, ensure_ascii=False).encode('utf-8'),
        headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=GEMINI_TIMEOUT) as response:
        result = json.load(response)
    if result.get('status') != 'completed':
        raise RuntimeError('상태가 completed 가 아닙니다 (%s)' % result.get('status'))
    audio = None
    for step in result.get('steps', []):
        if step.get('type') == 'model_output':
            for item in step.get('content', []):
                if item.get('type') == 'audio' and item.get('data'):
                    audio = item
    if not audio:
        raise RuntimeError('응답에 소리가 없습니다')
    return base64.b64decode(audio['data'])


_whisper = None


def _whisper_model():
    """받아쓰기 모델은 한 번만 불러 둔다(faster-whisper 는 Gemini 길에서만 쓴다)."""
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel(WHISPER_SIZE, device='cpu', compute_type='int8', cpu_threads=6)
    return _whisper


def whisper_paragraph_times(entry, audio_path):
    """소리를 받아쓴 뒤 원고 문단에 시간을 맞춘다 (build_sync.py 와 같은 align.align).

    받아쓰기 도구가 없거나 문단 수가 맞지 않으면 None 을 돌려준다 — 부르는 쪽에서 현수로 넘어간다.
    """
    import numpy as np
    import align
    raw = subprocess.check_output([
        _ffmpeg(), '-v', 'error', '-i', audio_path,
        '-ac', '1', '-ar', '16000', '-f', 's16le', '-'])
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    segments, _info = _whisper_model().transcribe(
        pcm, language='ko', vad_filter=True,
        vad_parameters={'min_silence_duration_ms': 400})
    segs = [{'s': round(x.start, 2), 'e': round(x.end, 2), 't': x.text.strip()}
            for x in segments]
    times = align.align(entry, segs)
    count = len(entry.get('paragraphs', []))
    if not times or len(times) != count:
        return None
    times = [round(t, 2) for t in times]
    # 첫 문단이 받아쓰기에서 제목과 한 덩어리로 잡혀 0.0 이 되면(짧은 첫 문단을 제목과 같이 «성령의 말씀이다»처럼 잘못 들어
    # 첫 닻을 못 잡은 경우), 첫 조각(제목 + 첫 문단)을 원고 글자 수 비율로 나눠 첫 문단 시작을 잡아 준다.
    # 첫 조각이 문단 2 시작(times[1])에서 끝나는 때만 — 조각에 문단 2 까지 들어가면 비율이 어긋나므로 건드리지 않는다.
    if times[0] == 0.0 and count > 1 and segs and segs[0]['s'] == 0.0 \
            and abs(segs[0]['e'] - times[1]) <= 0.1:
        drop = re.compile(r'[^가-힣0-9a-zA-Z]')
        title_len = len(drop.sub('', entry.get('title', '')))
        first_len = len(drop.sub('', ' '.join(lines_of(entry['paragraphs'][0]))))
        if title_len and first_len:
            times[0] = round(segs[0]['e'] * title_len / float(title_len + first_len), 2)
    return times


def gemini_tempo(text, seconds):
    """받은 소리가 GEMINI_PACE 보다 빠르면 얼마나 늦출지(1.0 = 그대로). 잘린 듯 짧은 소리는 건드리지 않는다."""
    letters = len(re.sub(r'[\W_]', '', text))
    if seconds < 10 or seconds < letters / 12.0:
        return 1.0
    return round(min(1.0, max(GEMINI_TEMPO_MIN, GEMINI_PACE * seconds / letters)), 3)


def widen_pauses(source, tempo, times, mp3):
    """문장·문단 사이 쉼을 육성처럼 넓혀 mp3 를 다시 쓴다. (새 길이, 새 문단 시각)을 돌려준다."""
    import numpy as np
    import pauses
    rate = 24000
    raw = subprocess.check_output([
        _ffmpeg(), '-v', 'error', '-i', source, '-af', 'atempo=%.3f,%s' % (tempo, GEMINI_TONE),
        '-ac', '1', '-ar', str(rate), '-f', 's16le', '-'])
    sound, moved = pauses.spread(np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0, rate, times)
    seconds = len(sound) / rate
    if any(b <= a for a, b in zip(moved, moved[1:])) or not all(0 <= t < seconds for t in moved):
        raise ValueError('문단 시각이 어긋남')
    made = mp3 + '.wide.mp3'
    subprocess.run([
        _ffmpeg(), '-v', 'error', '-y', '-f', 's16le', '-ar', str(rate), '-ac', '1', '-i', '-', '-b:a', '96k', made],
        input=(np.clip(sound, -1, 1) * 32767).astype(np.int16).tobytes(), check=True)
    os.replace(made, mp3)
    print('  쉼 넓힘: %.0f초 → %.0f초' % (len(raw) / 2 / rate, seconds))
    return seconds, moved


def synthesize_gemini(entry, text, out):
    """1순위 Gemini 3.8 Flash-Lite TTS. 성공하면 mp3 를 out 에 쓰고 문단 시작 시각을 돌려준다.

    키가 없거나 요청이 거절(401·403·429·5xx)·시간초과·응답 이상이면 None — 예외를 밖으로 내지 않는다.
    """
    key = gemini_key()
    if not key:
        return None
    number = entry['no']
    temp_dir = tempfile.mkdtemp(prefix='sayeon_gemini_')
    try:
        try:
            data = gemini_audio(text, key)
        except urllib.error.HTTPError as error:
            detail = error.read().decode('utf-8', 'replace')[:200].replace('\n', ' ')
            print('  %d 편: Gemini 거절 HTTP %d — 기존 현수(edge-tts)로 넘어갑니다. (%s)' % (number, error.code, detail))
            return None
        except Exception as error:
            print('  %d 편: Gemini 실패 %s(%s) — 기존 현수(edge-tts)로 넘어갑니다.' % (
                number, type(error).__name__, str(error)[:160]))
            return None

        source = os.path.join(temp_dir, 'gemini.wav')
        with open(source, 'wb') as stream:
            stream.write(data)
        mp3 = os.path.join(temp_dir, 'gemini.mp3')
        subprocess.check_call([
            _ffmpeg(), '-v', 'error', '-y', '-i', source,
            '-vn', '-af', GEMINI_TONE, '-ac', '1', '-ar', '24000', '-b:a', '96k', mp3])
        seconds = audio_duration(mp3)
        tempo = gemini_tempo(text, seconds)
        if tempo < 1:
            subprocess.check_call([
                _ffmpeg(), '-v', 'error', '-y', '-i', source, '-af', 'atempo=%.3f,%s' % (tempo, GEMINI_TONE),
                '-vn', '-ac', '1', '-ar', '24000', '-b:a', '96k', mp3])
            print('  %d 편: 소리 길이를 살짝 늘림 (%.0f초 → %.0f초, %.2f배)' % (number, seconds, audio_duration(mp3), tempo))
            seconds = audio_duration(mp3)
        chars = len(re.sub(r'\s', '', text))
        if seconds < 10 or os.path.getsize(mp3) < 10000:
            print('  %d 편: Gemini 소리가 너무 짧습니다(%.1f초) — 기존 현수(edge-tts)로 넘어갑니다.' % (number, seconds))
            return None
        if seconds < chars / 12.0:
            # 초당 12자보다 빠르면 말이 잘려 나간 것으로 본다(차분한 낭독은 보통 초당 3~5자).
            print('  %d 편: Gemini 소리가 원고에 비해 잘린 듯합니다(%.1f초, 글자 %d) — 기존 현수(edge-tts)로 넘어갑니다.'
                  % (number, seconds, chars))
            return None
        try:
            times = whisper_paragraph_times(entry, mp3)
        except Exception as error:
            print('  %d 편: Gemini 문단 시간표 실패 %s(%s) — 기존 현수(edge-tts)로 넘어갑니다.' % (
                number, type(error).__name__, str(error)[:120]))
            return None
        if not times:
            print('  %d 편: Gemini 문단 시간표를 맞추지 못했습니다 — 기존 현수(edge-tts)로 넘어갑니다.' % number)
            return None
        if (times != sorted(times) or any(b <= a for a, b in zip(times, times[1:]))
                or not all(0 <= x < seconds for x in times)):
            # 육성 시간표 검사(publish_recording.py)와 같은 기준 — 어긋난 표는 올리지 않고 현수로 넘어간다.
            print('  %d 편: Gemini 문단 시간표가 어긋났습니다(%s) — 기존 현수(edge-tts)로 넘어갑니다.' % (number, times))
            return None
        try:
            seconds, times = widen_pauses(source, tempo, times, mp3)
        except Exception as error:
            # 쉼을 넓히지 못해도 만든 소리는 그대로 쓴다.
            print('  %d 편: 쉼 넓히기 실패 %s(%s) — 받은 쉼 그대로 씁니다.' % (number, type(error).__name__, str(error)[:120]))
        shutil.move(mp3, out)
        print('  %d 편: Gemini 3.8 Flash-Lite TTS (%.0f초, 문단 %d, 글자 %d) → %s'
              % (number, seconds, len(times), chars, out))
        return times
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


async def synthesize(text, out):
    """음성과 문장 경계를 만들고, 필요한 경우 짧은 '왜?'를 별도로 잇는다."""
    if '왜?' not in text:
        return await synthesize_part(text, out)

    # 한 음절 질문은 현수 음성의 음높이가 순간적으로 튀는 경우가 있다.
    # 화면 원문은 그대로 두고 '왜?'만 같은 현수 목소리로 따로 생성해
    # 음높이와 속도를 낮춘 뒤 앞뒤 음성과 연결한다.
    pieces = [piece for piece in re.split(r'(왜\?)', text) if piece]
    boundaries = []
    char_offset = 0
    time_offset = 0.0
    with tempfile.TemporaryDirectory(prefix='sayeon_tts_') as temp_dir:
        audio_files = []
        for index, piece in enumerate(pieces):
            path = os.path.join(temp_dir, '%03d.mp3' % index)
            is_why = piece == '왜?'
            spoken = '왜' if is_why else piece
            part_boundaries = await synthesize_part(
                spoken, path,
                pitch='-18Hz' if is_why else '+0Hz',
                rate='-8%' if is_why else '+0%')
            boundaries.extend(
                (char_offset + pos, time_offset + when)
                for pos, when in part_boundaries)
            audio_files.append(path)
            char_offset += len(piece)
            time_offset += audio_duration(path)

        concat_list = os.path.join(temp_dir, 'files.txt')
        with io.open(concat_list, 'w', encoding='utf-8', newline='') as stream:
            for path in audio_files:
                stream.write("file '%s'\n" % path.replace("'", "'\\''"))
        subprocess.check_call([
            imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y',
            '-f', 'concat', '-safe', '0',
            '-i', concat_list, '-c', 'copy', out
        ])
    return boundaries


def paragraph_times(starts, boundaries):
    if not boundaries:
        raise RuntimeError('TTS 문장 시간 정보를 받지 못했습니다.')
    times = []
    for start in starts:
        following = [time for pos, time in boundaries if pos >= start]
        times.append(round(following[0] if following else boundaries[-1][1], 2))
    return times


def save_sync(no, times, rel_path=None):
    """문단 시간표를 넣는다.

    한 편에 올린 음성(육성)과 현수 음성이 둘 다 있을 수 있으므로
    **음성 파일 이름**(170.mp3)을 열쇠로 쓴다. 편 번호 하나로는 둘을 못 가린다.
    옛 자료는 번호 열쇠로 들어 있고 뷰어가 둘 다 읽는다.
    """
    sync = (json.load(io.open(SYNC, encoding='utf-8'))
            if os.path.exists(SYNC) else {})
    sync[os.path.basename(rel_path) if rel_path else str(no)] = times
    io.open(SYNC, 'w', encoding='utf-8', newline='').write(
        json.dumps(sync, ensure_ascii=False, separators=(',', ':')))


def link_audio(no, rel_path):
    """sayeon.json 의 그 항목에 tts 줄을 끼워 넣는다.

    통째로 다시 쓰지 않고 문자열만 갈아 끼워, diff 가 그 한 줄만 바뀌게 한다.
    """
    text = crypt.read_text(SAYEON)
    e = [x for x in json.loads(text) if x['no'] == no][0]
    if e.get('tts'):
        return False
    needle = ' {\n  "no": %d,\n  "title": "%s",\n' % (no, e['title'])
    if text.count(needle) != 1:
        raise SystemExit('%d 편 위치를 찾지 못했다 (%d 군데)' % (no, text.count(needle)))
    # 현수 음성은 "tts" 에, 올린 육성은 "audio" 에 적는다. 둘 다 있을 수 있고,
    # 뷰어는 설정의 '먼저 들을 음성' 에 따라 고른다(🎙️ 육성 / 🤖 현수).
    text = text.replace(
        needle, needle + '  "tts": "%s",\n' % rel_path, 1)
    crypt.write_text(SAYEON, text)
    return True


async def main(args):
    limit = 0
    if '--limit' in args:
        at = args.index('--limit')
        limit = int(args[at + 1])
        args = args[:at] + args[at + 2:]

    data = crypt.read_json(SAYEON)
    by_no = {x['no']: x for x in data}
    targets = ([x['no'] for x in data if not x.get('tts')]
               if args == ['--all'] else [int(a) for a in args])
    if limit:
        targets = targets[:limit]

    print('만들 편: %d 개' % len(targets))
    use_gemini = bool(gemini_key())
    if use_gemini:
        print('음성 순서: 1순위 Gemini 3.8 Flash-Lite TTS(%s) → 안 되면 기존 현수(edge-tts)' % GEMINI_VOICE)
    else:
        print('음성 순서: GEMINI_API_KEY 가 없어 기존 현수(edge-tts)로 만듭니다.')
    for no in targets:
        e = by_no.get(no)
        if e is None:
            print('  %d 편: 원고 없음' % no)
            continue
        if e.get('tts'):
            print('  %d 편: 이미 현수 음성 있음 (%s)' % (no, e['tts']))
            continue
        out = os.path.join(REPO, 'audio', '%d.mp3' % no)
        text, starts = build_text(e)
        times = synthesize_gemini(e, text, out) if use_gemini else None
        if times is not None:
            save_sync(no, times, 'audio/%d.mp3' % no)
            link_audio(no, 'audio/%d.mp3' % no)
            continue
        try:
            boundaries = await synthesize(text, out)
        except Exception:
            # 음성 서버가 거절하면 만들다 만 빈 파일이 남는다. 연결 전이므로 지우고 오류는 그대로 올린다.
            if os.path.exists(out):
                os.remove(out)
            raise
        save_sync(no, paragraph_times(starts, boundaries), 'audio/%d.mp3' % no)
        print('  %d 편: 현수(edge-tts) 문단 %d, 글자 %d → %s (%s bytes)'
              % (no, len(e.get('paragraphs', [])), len(text),
                 out, format(os.path.getsize(out), ',')))
        link_audio(no, 'audio/%d.mp3' % no)

    print('\n문단 시간표도 함께 만들었습니다.')


if __name__ == '__main__':
    if not sys.argv[1:]:
        raise SystemExit(__doc__)
    asyncio.run(main(sys.argv[1:]))
