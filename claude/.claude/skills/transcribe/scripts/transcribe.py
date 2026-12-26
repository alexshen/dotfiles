import argparse
import json
import os
import re
from datetime import datetime
from itertools import groupby
from pathlib import Path

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

import torch
from funasr import AutoModel

END_PUNC = set("。！？!?…")
SOFT_PUNC = set("，,、；;：:")
ALL_PUNC = END_PUNC | SOFT_PUNC
NO_LINE_START = ALL_PUNC | set("”’）)】》")
MAX_CHARS = 24
MAX_DUR_MS = 7000
MIN_CHARS = 5
PAUSE_MS = 400
PUNC_GAP_MS = 300

NANO_MODEL = "FunAudioLLM/Fun-ASR-Nano-2512"


def clean_text(text):
    return re.sub(r"<\|[^|]*\|>", "", text).strip()


def format_ts(ms):
    ms = max(int(ms), 0)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def join_tokens(tokens):
    out = ""
    for word, _, _ in tokens:
        if out and out[-1].isascii() and out[-1].isalpha() and word[0].isascii() and word[0].isalpha():
            out += " "
        out += word
    return out


def span_ms(tokens):
    return tokens[-1][2] - tokens[0][1]


def hard_split(tokens):
    lines = []
    remaining = tokens
    while remaining:
        total = len(join_tokens(remaining))
        if total <= MAX_CHARS and span_ms(remaining) <= MAX_DUR_MS:
            lines.append(remaining)
            break
        parts = max(-(-total // MAX_CHARS), -(-span_ms(remaining) // MAX_DUR_MS), 2)
        target = -(-total // parts)
        cur = []
        for token in remaining:
            cand = cur + [token]
            if (
                cur
                and token[0][-1] not in NO_LINE_START
                and (len(join_tokens(cand)) > target or span_ms(cand) > MAX_DUR_MS)
            ):
                break
            cur = cand
        lines.append(cur)
        remaining = remaining[len(cur):]
    return lines


def build_clauses(tokens):
    clauses, cur = [], []
    for i, token in enumerate(tokens):
        is_punc = token[0][-1] in ALL_PUNC
        if not cur and is_punc and clauses:
            clauses[-1].append(token)
            continue
        cur.append(token)
        gap_after = tokens[i + 1][1] - token[2] if i + 1 < len(tokens) else 10**9
        if is_punc or gap_after >= PAUSE_MS:
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    return clauses


def merge_short(clauses):
    merged, i = [], 0
    while i < len(clauses):
        cur = clauses[i]
        while (
            i + 1 < len(clauses)
            and len(join_tokens(cur)) < MIN_CHARS
            and cur[-1][0][-1] not in END_PUNC
            and len(join_tokens(cur + clauses[i + 1])) <= MAX_CHARS
            and clauses[i + 1][-1][2] - cur[0][1] <= MAX_DUR_MS
        ):
            i += 1
            cur = cur + clauses[i]
        merged.append(cur)
        i += 1

    lines = []
    for clause in merged:
        if (
            lines
            and len(join_tokens(clause)) < MIN_CHARS
            and lines[-1][-1][0][-1] not in END_PUNC
            and len(join_tokens(lines[-1] + clause)) <= MAX_CHARS
            and clause[-1][2] - lines[-1][0][1] <= MAX_DUR_MS
        ):
            lines[-1] = lines[-1] + clause
        else:
            lines.append(clause)
    return lines


def cue_times(tokens):
    start = tokens[0][1]
    i = len(tokens) - 1
    while i >= 0 and tokens[i][0][-1] in ALL_PUNC:
        i -= 1
    if i < 0:
        return start, tokens[-1][2]
    end = tokens[i][2]
    for token in tokens[i + 1:]:
        if token[0][-1] in ALL_PUNC and token[1] - end <= PUNC_GAP_MS:
            end = max(end, token[2])
    return start, end


def split_tokens(tokens):
    lines = []
    for clause in merge_short(build_clauses(tokens)):
        if len(join_tokens(clause)) > MAX_CHARS or span_ms(clause) > MAX_DUR_MS:
            lines.extend(hard_split(clause))
        else:
            lines.append(clause)
    return lines


def torch_forced_align(log_probs, targets, blank=0):
    """Pure-PyTorch CTC Viterbi fallback for funasr's torchaudio forced_align."""
    log_probs = log_probs.detach().cpu().float()
    targets = targets.to(torch.long).cpu()
    t_len, _ = log_probs.shape
    n_tokens = targets.shape[0]
    if n_tokens == 0 or t_len < n_tokens:
        return []

    states = 2 * n_tokens + 1
    ext = torch.full((states,), blank, dtype=torch.long)
    ext[1::2] = targets
    emit = log_probs[:, ext]
    neg_inf = torch.finfo(emit.dtype).min
    alpha = torch.full((t_len, states), neg_inf)
    back = torch.zeros((t_len, states), dtype=torch.long)
    idx = torch.arange(states)
    allowed_skip = torch.zeros(states, dtype=torch.bool)
    allowed_skip[1::2] = True

    alpha[0, 0] = emit[0, 0]
    alpha[0, 1] = emit[0, 1]
    for t in range(1, t_len):
        prev = alpha[t - 1]
        best = prev.clone()
        bp = idx.clone()
        left1 = torch.cat([prev.new_full((1,), neg_inf), prev[:-1]])
        m = left1 > best
        best = torch.where(m, left1, best)
        bp = torch.where(m, idx - 1, bp)
        left2 = torch.cat([prev.new_full((2,), neg_inf), prev[:-2]])
        m2 = allowed_skip & (left2 > best)
        best = torch.where(m2, left2, best)
        bp = torch.where(m2, idx - 2, bp)
        alpha[t] = best + emit[t]
        back[t] = bp

    last = alpha[-1]
    state = states - 1 if last[-1] >= last[-2] else states - 2
    path = [0] * t_len
    for t in range(t_len - 1, -1, -1):
        path[t] = state
        if t > 0:
            state = back[t, state].item()

    align = ext[torch.tensor(path)]
    scores = log_probs[torch.arange(t_len), align].tolist()
    items = []
    for token, group in groupby(enumerate(align.tolist()), key=lambda x: x[1]):
        if token == blank:
            continue
        g = list(group)
        start, end = g[0][0], g[-1][0] + 1
        items.append(
            {
                "token": token,
                "start_time": start,
                "end_time": end,
                "score": round(max(scores[start:end]), 3),
            }
        )
    return items


def install_forced_align_fallback():
    try:
        import torchaudio  # noqa: F401
        return
    except ImportError:
        pass
    import funasr.models.fun_asr_nano.model as nano_model

    nano_model.forced_align = torch_forced_align


def transcribe_sensevoice(args):
    model = AutoModel(
        model="iic/SenseVoiceSmall",
        vad_model="fsmn-vad",
        vad_kwargs={"max_single_segment_time": 30000, "device": "cpu"},
        hub="ms",
        device=args.device or "mps",
        disable_update=True,
    )
    return model.generate(
        input=args.audio,
        language=args.language or "zh",
        use_itn=True,
        batch_size_s=60,
        merge_vad=True,
        merge_length_s=15,
        sentence_timestamp="vad",
        output_timestamp=True,
    )[0]


def transcribe_funasr_nano(args):
    install_forced_align_fallback()
    model = AutoModel(
        model=NANO_MODEL,
        vad_model="fsmn-vad",
        vad_kwargs={"max_single_segment_time": 30000, "device": "cpu"},
        hub="ms",
        device=args.device or "mps",
        disable_update=True,
    )
    return model.generate(
        input=args.audio,
        language=args.language or "中文",
        hotwords=args.hotwords,
        itn=True,
        sentence_timestamp="vad",
        llm_kwargs={"do_sample": False},
    )[0]


def extract_tokens(model_name, res, full_text):
    if model_name == "sensevoice":
        words = res.get("words") or []
        timestamps = res.get("timestamp") or []
        if (
            words
            and len(words) == len(timestamps)
            and re.sub(r"\s", "", "".join(words)) == re.sub(r"\s", "", full_text)
        ):
            return [(w, int(s), int(e)) for w, (s, e) in zip(words, timestamps) if w]
        return None

    timestamps = res.get("timestamps") or []
    words = [t["token"] for t in timestamps]
    ts_pairs = [
        [int(round(float(t["start_time"]) * 1000)), int(round(float(t["end_time"]) * 1000))]
        for t in timestamps
    ]
    if words and re.sub(r"\s", "", "".join(words)) == re.sub(r"\s", "", full_text):
        return [(w, s, e) for w, (s, e) in zip(words, ts_pairs) if w]
    return None


def build_segments(model_name, res):
    full_text = clean_text(res.get("text", ""))
    tokens = extract_tokens(model_name, res, full_text)
    if tokens:
        segments = []
        for line in split_tokens(tokens):
            start, end = cue_times(line)
            segments.append({"start": start, "end": end, "text": join_tokens(line).strip()})
    else:
        segments = [
            {"start": s["start"], "end": s["end"], "text": clean_text(s["text"])}
            for s in res.get("sentence_info", [])
        ]
    segments = [s for s in segments if s["text"]]
    if not segments:
        segments = [{"start": 0, "end": 0, "text": full_text}]
    return segments


def resolve_output_paths(args, parser):
    values = {
        "basename": Path(args.audio).stem,
        "model": args.model,
        "time": datetime.now().strftime("%Y%m%d-%H%M%S"),
    }
    try:
        name = args.name_format.format_map(values)
    except (KeyError, IndexError, ValueError) as e:
        parser.error(f"invalid --name-format: {e}")
    out_dir = Path(args.out_dir) if args.out_dir else Path(args.audio).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    srt = out_dir / f"{name}.srt"
    txt = out_dir / f"{name}.txt"
    raw = out_dir / f"{name}.json" if args.raw else None
    return srt, txt, raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("audio")
    parser.add_argument("--model", choices=["sensevoice", "funasr-nano"], default="sensevoice")
    parser.add_argument("--out-dir", help="output directory, defaults to the audio directory")
    parser.add_argument(
        "--name-format",
        default="{basename}",
        help="output file name format without extension; placeholders: "
        "{basename}, {model}, {time} (e.g. '{basename}_{model}_{time}')",
    )
    parser.add_argument("--raw", action="store_true", help="also save the raw result JSON")
    parser.add_argument("--device", help="defaults to mps for both models; VAD always runs on cpu")
    parser.add_argument("--language", help="defaults to zh for sensevoice and 中文 for funasr-nano")
    parser.add_argument("--hotwords", nargs="*", default=[])
    args = parser.parse_args()

    srt_path, txt_path, raw_path = resolve_output_paths(args, parser)
    if args.model == "sensevoice":
        res = transcribe_sensevoice(args)
    else:
        res = transcribe_funasr_nano(args)
    if raw_path:
        raw_path.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")

    segments = build_segments(args.model, res)

    srt_lines = []
    for i, seg in enumerate(segments, 1):
        srt_lines.append(str(i))
        srt_lines.append(f"{format_ts(seg['start'])} --> {format_ts(seg['end'])}")
        srt_lines.append(seg["text"])
        srt_lines.append("")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    txt = "\n".join(seg["text"] for seg in segments)
    txt_path.write_text(txt + "\n", encoding="utf-8")
    print(f"segments: {len(segments)}")
    print(f"srt: {srt_path}")
    print(f"txt: {txt_path}")
    if raw_path:
        print(f"raw: {raw_path}")


if __name__ == "__main__":
    main()
