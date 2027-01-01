"""녹음본(Gemini 목소리)의 쉬는 시간을 다듬는다. 말소리는 건드리지 않고 말이 없는 곳만 바꾼다.

2027-01-01 사용자 요청.
- 말 앞의 들숨 소리를 지운다. 낭독 지침에서 '숨' 이라는 말을 빼도 이 목소리는 숨소리를 낸다.
- 문장 사이는 0.7초, 문단 사이는 내용에 따라 다르게 쉰다: 이어지면 1.0초, 완전히 바뀌면 1.8초, 모르면 1.2초.
소리를 통째로 늘리는 것(테이프 늘어진 느낌)과 음색 조정(먹먹하고 멀게 들림)은 해 보고 뺐다.
0.33초보다 짧은 틈은 낱말·구절 사이라 그대로 둔다('ㄱ·ㅂ' 받침의 막힘일 수도 있다).
"""
import re

import numpy as np

SENTENCE = (0.7, 0.9)                          # 문장 사이 쉼의 아래·위(초)
SAME, NORMAL, CHANGE = 1.0, 1.2, 1.8           # 문단 사이 쉼(초): 내용이 이어짐 · 모름 · 완전히 바뀜
NEAR = 1.3                                     # 받아쓰기로 얻은 문단 시각에서 이 안의 쉼을 문단 쉼으로 본다(초)
LINKS = ('그러니', '그러므로', '그러면', '그러나', '그런데', '그렇', '그러하', '그리고', '그래서', '그래야', '그것', '그같이',
         '따라서', '왜냐', '왜?', '또한', '또 ', '하지만', '이렇', '이러', '이것', '이같이', '이와 같이', '즉', '곧')


def _stems(lines):
    """낱말 앞 두 글자. 조사·어미가 달라도 같은 낱말인지 어림한다."""
    return {w[:2] for w in re.findall(r'[가-힣]{2,}', ' '.join(lines))} - {'너희', '그렇', '그러', '이렇', '하나', '것이', '어떻'}


def gaps_for(paragraphs, changes=None):
    """문단마다 바로 앞에 둘 쉼(초). changes 는 내용이 새로 시작되는 문단 번호(1부터) 목록이다.

    목록이 없으면 어림한다. 잇는 말로 시작하면 이어짐, 앞 문단과 겹치는 낱말이 하나도 없으면 바뀜, 나머지는 모름.
    """
    out = [NORMAL]
    for i in range(1, len(paragraphs)):
        if changes is not None:
            out.append(CHANGE if i + 1 in changes else SAME)
        elif ' '.join(paragraphs[i]).lstrip('“‘"\' ').startswith(LINKS):
            out.append(SAME)
        elif paragraphs[i - 1][-1].rstrip('”’"\' ').endswith('?') or _stems(paragraphs[i]) & _stems(paragraphs[i - 1]):
            out.append(NORMAL)
        else:
            out.append(CHANGE)
    return out


def _levels(x, rate):
    hop = rate // 100
    frames = x[:len(x) // hop * hop].reshape(-1, hop)
    level = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-6)
    return level, np.percentile(level, 85)


def hush_breaths(x, rate):
    """말 앞의 들숨을 조용하게 만든 소리와 지운 곳 수를 돌려준다.

    조용한 뒤에 나오고, 말보다 14dB 넘게 작고, 목소리 떨림이 없고, 0.25~0.9초이며, 바로 뒤에 말이 나오는 소리만 들숨으로 본다.
    'ㅅ·ㅎ·ㅊ' 첫소리는 0.25초보다 짧아 걸리지 않는다. 그래도 말 바로 앞 0.06초는 남겨 둔다.
    """
    level, high = _levels(x, rate)
    hop, n = rate // 100, len(level)
    soft = (level > high - 58) & (level < high - 14)
    for i in np.where(soft)[0]:
        w = x[max(0, i - 2) * hop:(i + 3) * hop]
        w = w - w.mean()
        power = np.correlate(w, w, 'full')[len(w) - 1:]
        if power[0] > 0 and power[rate // 350:rate // 80].max() / power[0] >= 0.55:
            soft[i] = False                    # 목소리 떨림이 있으면 말이다
    gain = np.ones(len(x), np.float32)
    fade, count, i = int(0.03 * rate), 0, 0
    while i < n:
        if not soft[i]:
            i += 1
            continue
        j = i
        while j < n and soft[j]:
            j += 1
        after = level[j:j + 12]
        if 25 <= j - i <= 90 and i > 20 and (level[i - 20:i] < high - 50).mean() > 0.6 \
                and after.size and after.max() > high - 12:
            a, b = max(fade, (i - 5) * hop), (j - 6) * hop
            gain[a:b] = 0.02
            gain[a - fade:a] = np.linspace(1, 0.02, fade)
            gain[b:b + fade] = np.linspace(0.02, 1, fade)
            count += 1
        i = j
    return x * gain, count


def find(x, rate):
    """조용한 곳 목록 [(시작, 끝)] (초). 문턱은 그 소리의 바닥과 말소리 사이에서 정한다."""
    level, high = _levels(x, rate)
    level = np.convolve(level, np.ones(3) / 3, 'same')
    low = max(np.percentile(level, 4), high - 64)   # 완전히 빈 소리가 섞여 있어도 문턱이 내려가지 않게 한다
    quiet = level < low + (high - low) * 0.38
    out, i = [], 0
    while i < len(quiet):
        if not quiet[i]:
            i += 1
            continue
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - i >= 8:
            out.append((i / 100, j / 100))
        i = j
    return out


def spread(x, rate, times, wants):
    """쉼을 다듬은 소리와 새 문단 시각을 돌려준다.

    x 는 -1~1 실수 한 줄 소리, times 는 문단 시작 시각(초), wants 는 문단마다 바로 앞에 둘 쉼(초).
    """
    total = len(x) / rate
    gaps = [g for g in find(x, rate) if g[0] > 0.3 and g[1] < total - 0.3]
    paragraph, starts = {}, []
    for t, want in zip(times, wants):
        near = [k for k, g in enumerate(gaps)
                if abs(g[1] - t) <= NEAR and g[1] - g[0] >= 0.25 and k not in paragraph
                and (not starts or g[1] > starts[-1])]
        if t > 0.3 and near:
            # 문단 사이는 대개 둘레에서 가장 긴 쉼이다. 길이가 비슷하면 받아쓰기 시각에 가까운 쪽을 고른다.
            k = max(near, key=lambda k: gaps[k][1] - gaps[k][0] - 0.5 * abs(gaps[k][1] - t))
            paragraph[k] = want
            starts.append(gaps[k][1])
        else:
            starts.append(t)
    edits = []                                 # (자를 곳 시작, 끝, 그 자리에 넣을 빈 소리) — 샘플 단위
    for k, (a, b) in enumerate(gaps):
        size, middle = b - a, (a + b) / 2
        want = paragraph.get(k)
        if want is None:
            if size < 0.33:
                continue
            want = min(max(size, SENTENCE[0]), SENTENCE[1])
        drop = max(0.0, size - want)
        edits.append((int((middle - drop / 2) * rate), int((middle + drop / 2) * rate), int(max(0.0, want - size) * rate)))
    fade = max(1, rate // 200)
    down = np.linspace(1, 0, fade, dtype=np.float32)
    pieces, last = [], 0
    for begin, end, extra in edits + [(len(x), len(x), 0)]:
        piece = x[last:begin].copy()
        if len(piece) > fade * 2:
            if last:
                piece[:fade] *= down[::-1]
            if begin < len(x):
                piece[-fade:] *= down
        pieces += [piece, np.zeros(extra, np.float32)]
        last = end
    moved = [round(t + sum(extra - (end - begin) for begin, end, extra in edits if end <= t * rate) / rate, 2)
             for t in starts]
    return np.concatenate(pieces), moved
