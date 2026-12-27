# say(text, voice, speed) -> float32 24 kHz. Kokoro-82M (Apache-2.0), local, free. Files live in k/ (model.onnx, tokenizer.json, <voice>.bin)
import os,json,numpy as np,onnxruntime as ort,espeakng_loader,scipy.io.wavfile as wf,re
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from phonemizer import phonemize
EspeakWrapper.set_library(espeakng_loader.get_library_path())
try: EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
except Exception: pass
K=os.path.dirname(os.path.abspath(__file__))+'/k/'
voc=json.load(open(K+'tokenizer.json'))['model']['vocab']
S=ort.InferenceSession(K+'model.onnx',providers=['CPUExecutionProvider'])
def say(t,v,sp=1.):
    p=phonemize(t,'en-us','espeak',preserve_punctuation=True,with_stress=True).strip()
    for a,b in(('ʲ','j'),('r','ɹ'),('x','k'),('ɬ','l'),('ɚ','əɹ'),('oʊ','O'),('aɪ','I'),('eɪ','A'),('aʊ','W'),('ɔɪ','Y'),('dʒ','ʤ'),('tʃ','ʧ'),('ː','ː')): p=p.replace(a,b)
    ids=[voc[c] for c in p if c in voc]; st=np.fromfile(K+v+'.bin',np.float32).reshape(-1,1,256)[len(ids)]
    return S.run(None,dict(input_ids=np.array([[0]+ids+[0]],np.int64),style=st,speed=np.array([sp],np.float32)))[0].squeeze().astype(np.float32)
