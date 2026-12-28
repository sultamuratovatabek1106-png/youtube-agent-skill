import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('base.en',compute_type='int8',local_files_only=True)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,i=m.transcribe(a); print(f,round(len(a)/16000,1),'|',' '.join(x.text for x in s))
