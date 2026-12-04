# "Kimble" voice: zero-shot clone with ZipVoice (sherpa-onnx), fully offline.
import sys, sherpa_onnx, soundfile as sf, librosa, numpy as np
H = ''
D = H + 'sherpa-onnx-zipvoice-distill-int8-zh-en-emilia/'
REF = 'kimble_ref.wav'
REF_TEXT = "Listen, whoever you're trying to call right now, I'm sorry to disappoint you, but they are not here. As a matter of fact, they're in the bathroom, shitting their brains out because they had turkey."
_tts = None
def tts():
    global _tts
    if _tts is None:
        _tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
            zipvoice=sherpa_onnx.OfflineTtsZipvoiceModelConfig(tokens=D + 'tokens.txt', encoder=D + 'encoder.int8.onnx',
                decoder=D + 'decoder.int8.onnx', vocoder=H + 'vocos_24khz.onnx', data_dir=D + 'espeak-ng-data',
                lexicon=D + 'lexicon.txt,' + H + 'lexicon-en-us.txt'), num_threads=2)))
    return _tts
def say(text, out, speed=1.0, steps=16):
    ref, sr = librosa.load(REF, sr=24000)
    g = sherpa_onnx.GenerationConfig()
    g.reference_audio = ref; g.reference_sample_rate = sr; g.reference_text = REF_TEXT
    g.num_steps = steps; g.speed = speed; g.extra["min_char_in_sentence"] = "30"
    a = tts().generate(text, g)
    x = np.asarray(a.samples, dtype=np.float32)
    pk = float(np.abs(x).max()) or 1.0
    print('raw peak', round(pk, 2))
    x = x * (0.7 / pk)                      # headroom: no clipping
    sf.write(out, x, a.sample_rate)
    return len(a.samples) / a.sample_rate
if __name__ == '__main__':
    print(say(sys.argv[1], sys.argv[2]))
