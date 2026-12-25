import cv2,glob,numpy as np
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor as P
cv2.setNumThreads(1);NN=np.load('n.npy')
D=defaultdict(list)
for x in glob.glob('fx/*.jpg'): D[int(x[3:].split('_')[0])].append(x)
def f(i):
    F=D[i];a=np.zeros((1920,1080,3),np.uint16)
    for x in F:a+=cv2.imread(x)
    cv2.imwrite(f'av/{i:04d}.png',((a+len(F)//2)//len(F)).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    print('missing',[i for i in range(0,1400) if len(D[i])!=NN[i]])
    with P(4) as p: list(p.map(f,range(0,1400),chunksize=8))
