# Lines -> a/<id>.wav + a/v.json. Dog or creature voice: say() with am_fenrir, then scipy.signal.resample_poly(a,100,122) (higher pitch), speed .66-.80
import sys,os,json,numpy as np,scipy.io.wavfile as wf
from say import say
N,M,O,W='am_michael','am_puck','af_heart','bf_emma' if os.path.exists('k/bf_emma.bin') else 'af_heart'
L=[('n1',N,'You can rewind ten seconds.',1.05),('n2',N,'But only a hundred times.',1.02),
('w1','am_fenrir','Enjoy your meal!',1.05),('m1',M,'You too!',1.),('n3',N,'You fix every awkward moment.',1.05),
('n4',N,'You win every game.',1.),
('n5',N,'And you waste them.',.98),('n6',N,"Until there's one left.",.92),
('o1',O,'Hi honey! Got a minute?',.98),('m2',M,"Mom, I'm busy.",1.),
('m3',M,'Hi, Mom.',.86),('m4',M,'Tell me everything.',.88),
('n7',N,'Ninety-nine for mistakes.',.92),('n8',N,'The last one for her.',.86)]
out={}
for i,v,t,s in L:
    a=say(t,v,s); g=np.abs(a); k=np.where(g>.024*g.max())[0]; a=a[max(0,k[0]-700):k[-1]+2200]
    n=min(300,len(a)); a[:n]*=np.linspace(0,1,n); a[-1500:]*=np.linspace(1,0,1500)
    r=np.sqrt((a[np.abs(a)>.03]**2).mean()); a=np.clip(a*.13/r,-.97,.97); wf.write(f'a/{i}.wav',24000,a.astype(np.float32)); out[i]=dict(text=t,dur=len(a)/24000)
json.dump(out,open('a/v.json','w'),indent=0); print({k:round(v['dur'],2) for k,v in out.items()})
