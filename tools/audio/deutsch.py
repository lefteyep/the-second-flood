"""Deutsche Sprachausgabe: Piper-Modelle aus der CC0-Stimme von Thorsten Müller (Mann) und der Stimme Eva K. aus dem M-AILABS-Sprachdatensatz (Frau, auch für Verkauf frei, Urhebervermerk nötig). Lautschrift: espeak-ng."""
import os, json, functools, unicodedata
import numpy as np
M = os.environ.get('PIPER', os.path.expanduser('~/models'))
NAME = {'thorsten': ('vits-piper-de_DE-thorsten-high', 'de_DE-thorsten-high'), 'gefuehl': ('vits-piper-de_DE-thorsten_emotional-medium', 'de_DE-thorsten_emotional-medium'), 'eva': ('vits-piper-de_DE-eva_k-x_low', 'de_DE-eva_k-x_low')}
@functools.lru_cache(None)
def modell(n):
    import onnxruntime as ort
    d, f = NAME[n]; o = ort.SessionOptions(); o.intra_op_num_threads = 1; return ort.InferenceSession(f'{M}/{d}/{f}.onnx', o, providers=['CPUExecutionProvider']), json.load(open(f'{M}/{d}/{f}.onnx.json'))
@functools.lru_cache(None)
def espeak():
    import espeakng_loader
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
    from phonemizer.backend import EspeakBackend
    return EspeakBackend('de', preserve_punctuation=True, with_stress=True, language_switch='remove-flags')
def sag(text, stimme='thorsten', gefuehl=None, tempo=1., leben=.8, saat=1):
    """-> (Ton, Abtastrate). gefuehl: angry, disgusted, drunk, neutral, sleepy, surprised, whisper, amused"""
    s, c = modell('gefuehl' if gefuehl else stimme); ph = unicodedata.normalize('NFD', espeak().phonemize([text])[0].strip()); m = c['phoneme_id_map']; ids = [*m['^'], *m['_']]
    for p in ph:  # Piper wurde mit zerlegten Zeichen trainiert: ç ist dort c
        if p in m: ids += [*m[p], *m['_']]
    ids += m['$']; f = {'input': np.array([ids], np.int64), 'input_lengths': np.array([len(ids)], np.int64), 'scales': np.array([.667, 1 / tempo, leben], np.float32)}
    if gefuehl: f['sid'] = np.array([c['speaker_id_map'][gefuehl]], np.int64)
    return s.run(None, f)[0].squeeze().astype(float), c['audio']['sample_rate']
