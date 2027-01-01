"""녹음본(Gemini 목소리)의 쉬는 간격을 육성처럼 넓힌다. 글자 소리는 늘리지 않고 조용한 곳에만 쉼을 더한다.

2027-01-01 사용자 요청. 소리를 통째로 0.8배로 늘리면 테이프가 늘어진 것처럼 들려서 이 방법으로 바꿨다.
잰 값(가운데): 육성은 문단 쉼 0.88초·문장 쉼 0.58초, Gemini 는 0.54초·0.40초였다. 단어 쉼은 0.17초·0.14초로 비슷하다.
0.18초보다 짧은 틈은 'ㄱ·ㅂ' 같은 받침 소리의 막힘일 수 있어 건드리지 않는다(말이 끊겨 들린다).
"""
import numpy as np

PARAGRAPH = 1.2        # 문단 사이 쉼(초). 이보다 짧으면 이만큼 늘린다
SENTENCE = 1.35        # 문장 쉼(0.33초 이상)에 곱하는 값
SENTENCE_RANGE = (0.6, 0.95)
PHRASE = 1.3           # 구절 쉼(0.18~0.33초)에 곱하는 값
NEAR = 1.3             # 받아쓰기로 얻은 문단 시각에서 이 안에 있는 쉼을 문단 쉼으로 본다(초)


def find(x, rate):
    """조용한 곳 목록 [(시작, 끝, 가장 조용한 자리)] (초). 문턱은 그 소리의 바닥과 말소리 사이에서 정한다."""
    hop = rate // 100
    frames = x[:len(x) // hop * hop].reshape(-1, hop)
    level = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-6)
    level = np.convolve(level, np.ones(3) / 3, 'same')
    high = np.percentile(level, 85)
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
            out.append((i / 100, j / 100, (i + int(np.argmin(level[i:j]))) / 100 + 0.005))
        i = j
    return out


def spread(x, rate, times):
    """쉼을 넓힌 소리와 새 문단 시각을 돌려준다. x 는 -1~1 실수 한 줄 소리, times 는 문단 시작 시각(초)."""
    total = len(x) / rate
    gaps = [g for g in find(x, rate) if g[0] > 0.3 and g[1] < total - 0.3]
    paragraph, starts = set(), []
    for t in times:
        near = [k for k, g in enumerate(gaps)
                if abs(g[1] - t) <= NEAR and g[1] - g[0] >= 0.25 and k not in paragraph
                and (not starts or g[1] > starts[-1])]
        if t > 0.3 and near:
            # 문단 사이는 대개 둘레에서 가장 긴 쉼이다. 길이가 비슷하면 받아쓰기 시각에 가까운 쪽을 고른다.
            k = max(near, key=lambda k: gaps[k][1] - gaps[k][0] - 0.5 * abs(gaps[k][1] - t))
            paragraph.add(k)
            starts.append(gaps[k][1])
        else:
            starts.append(t)
    adds = []
    for k, (a, b, at) in enumerate(gaps):
        size = b - a
        if k in paragraph:
            want = PARAGRAPH
        elif size >= 0.33:
            want = min(max(size * SENTENCE, SENTENCE_RANGE[0]), SENTENCE_RANGE[1])
        elif size >= 0.18:
            want = size * PHRASE
        else:
            continue
        if want > size:
            adds.append((at, want - size))
    fade = max(1, rate // 200)
    down = np.linspace(1, 0, fade, dtype=np.float32)
    pieces, last = [], 0
    for at, extra in adds:
        cut = int(at * rate)
        piece = x[last:cut].copy()
        if last and len(piece) > fade:
            piece[:fade] *= down[::-1]
        if len(piece) > fade:
            piece[-fade:] *= down
        pieces += [piece, np.zeros(int(extra * rate), np.float32)]
        last = cut
    tail = x[last:].copy()
    if last and len(tail) > fade:
        tail[:fade] *= down[::-1]
    pieces.append(tail)
    moved = [round(t + sum(extra for at, extra in adds if at < t), 2) for t in starts]
    return np.concatenate(pieces), moved
