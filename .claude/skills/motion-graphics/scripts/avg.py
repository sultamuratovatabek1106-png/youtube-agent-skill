"""avg.py ПРОЕКТ — складывает подкадры fx/ в готовые кадры av/ (размытие движения)."""
import cv2,glob,json,os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1);P=sys.argv[1];d=json.load(open(P+'/plan.json'))
def f(i):
    n=d['sub'][i];F=glob.glob(f'{P}/fx/{i}_*_{n}.jpg')
    if len(F)!=n:return i
    a=np.zeros((1920,1080,3),np.uint16)
    for x in F:a+=cv2.imread(x)
    cv2.imwrite(f'{P}/av/{i:04d}.png',((a+n//2)//n).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
def src(i):                      # начало ролика: кадр исходника без изменений
    x=cv2.imread(f'{P}/src/{i+1:04d}.jpg')
    if x is None:return i
    cv2.imwrite(f'{P}/av/{i:04d}.png',x,[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    os.makedirs(P+'/av',exist_ok=True)
    with ProcessPoolExecutor() as p:
        bad=[i for i in list(p.map(src,range(d['from'])))+list(p.map(f,range(d['from'],len(d['sub'])),chunksize=8)) if i is not None]
    if bad:sys.exit(f'не хватает кадров: {bad[:20]} (всего {len(bad)})')
    print('кадров готово:',len(d['sub']))
