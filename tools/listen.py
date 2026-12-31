"""Local speech timing drafts for review. Keep source-language material in work/source."""
import io
import json
import sys
from faster_whisper import WhisperModel
import av
import numpy as np
from disc import files, get, work

folder = work / 'source'
target = folder / 'speech'
target.mkdir(exist_ok=True)
model = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=5,
                     download_root=str(folder / 'asr-model'))
for name in files:
    if not name.endswith('.SFD'):
        continue
    stem = name.split('/')[-1][:-4]
    if len(sys.argv)>1 and stem not in sys.argv[1:]:
        continue
    path = target / (stem+'.json')
    if path.exists():
        continue
    resampler = av.AudioResampler(format='flt',layout='mono',rate=16000)
    with av.open(io.BytesIO(get(name)),format='mpeg') as src:
        samples = [part.to_ndarray().ravel() for frame in src.decode(audio=0)
                   for part in resampler.resample(frame)]
        samples.extend(part.to_ndarray().ravel() for part in resampler.resample(None))
    pcm = np.concatenate(samples)
    print(stem, len(pcm)/16000, flush=True)
    segments, _ = model.transcribe(pcm, language='ja', beam_size=3, vad_filter=True,
                                   word_timestamps=True, condition_on_previous_text=False)
    rows = [[round(s.start*30),round(s.end*30),s.text,
             [[round(w.start*30),round(w.end*30),w.word,round(w.probability,2)]
              for w in s.words]] for s in segments]
    path.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
    print(len(rows), flush=True)
