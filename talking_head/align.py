"""Letter timings for a spoken line: forced alignment of the known text to the audio
(torchaudio WAV2VEC2_ASR_BASE_960H, MIT, English). Writes [[letter, start_s, end_s], ...].
MMS_FA did this before; its weights are CC-BY-NC, so not for a paid school."""
import sys, json, argparse
import torch, soundfile as sf
from torchaudio.functional import forced_align, merge_tokens
from torchaudio.pipelines import WAV2VEC2_ASR_BASE_960H as bundle


def spoken_letters(text):
    words = [''.join(c for c in w.lower() if 'a' <= c <= 'z') for w in text.replace('-', ' ').split()]
    return [w for w in words if w]


def align(wav16k, text):
    d, sr = sf.read(wav16k, dtype='float32')
    if d.ndim > 1: d = d.mean(1)
    wav = torch.from_numpy(d)[None]
    ids = {c: i for i, c in enumerate(bundle.get_labels())}      # 0 is the blank, '|' the gap between words
    line = '|'.join(spoken_letters(text))
    with torch.inference_mode():
        em, _ = bundle.get_model()(wav)
        em = em.log_softmax(-1)
    path, score = forced_align(em, torch.tensor([[ids[c.upper()] for c in line]], dtype=torch.int32), blank=0)
    spans = merge_tokens(path[0], score[0].exp())
    ratio = wav.shape[1] / em.shape[1] / sr
    return [[c, round(s.start * ratio, 3), round(s.end * ratio, 3)] for c, s in zip(line, spans) if c != '|']


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('wav16k'); ap.add_argument('text_file'); ap.add_argument('out')
    a = ap.parse_args()
    out = align(a.wav16k, open(a.text_file, encoding='utf-8').read())
    json.dump(out, open(a.out, 'w'))
    print(f'aligned {len(out)} letters')   # counts only: the line's text stays out of public logs
