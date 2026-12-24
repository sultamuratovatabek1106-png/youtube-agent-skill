"""hero.py ПРОЕКТ НОМЕР_КАДРА [имя.png] — вырезанный человек из кадра для MG.poster / depth / quote.
Берёт web/f/pNNNN.webp (сначала matte.py) или любую картинку с прозрачным фоном: python3 hero.py ПРОЕКТ фото.png имя.png
Обрезает пустые края, растворяет низ, кладёт в web/f/."""
import sys,os,cv2,numpy as np
P,src=sys.argv[1:3];out=sys.argv[3] if len(sys.argv)>3 else 'hero.png'
f=src if os.path.exists(src) else next((q for q in (f'{P}/web/f/p{int(src):04d}.webp',f'{P}/web/f/p{src}.webp') if os.path.exists(q)),None) if src.isdigit() else None
if not f:sys.exit(f'нет кадра {src}: сначала matte.py' if src.isdigit() else f'нет файла {src}')
x=cv2.imread(f,cv2.IMREAD_UNCHANGED)
if x is None or x.ndim<3 or x.shape[2]!=4:sys.exit(f'{f}: нет прозрачного фона, сначала вырежьте человека')
n,l,st,_=cv2.connectedComponentsWithStats((x[...,3]>90).astype(np.uint8))
if n<2:sys.exit('человек в кадре не найден')
k=1+st[1:,4].argmax();a=x[...,3].astype(float);a[cv2.dilate((l==k).astype(np.uint8),np.ones((9,9)))==0]=0   # только самый большой кусок, мусор убираем
X,Y,W,H=st[k,:4]
# низ до первой строки, где силуэт уже рваный (предметы на столе): ширина упала ниже 45 % от наибольшей
w=(a[Y:Y+H]>90).sum(1);b=np.where((np.arange(H)>H*.6)&(w<w.max()*.45))[0];H=int(b[0]) if len(b) else H
a=a[Y:Y+H,X:X+W];m=max(20,H//9);a*=np.clip((H-np.arange(H))/m,0,1)[:,None]
o=x[Y:Y+H,X:X+W].copy();o[...,3]=a.round();s=min(2,1300/H)
if s>1:o=cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
cv2.imwrite(f'{P}/web/f/{out}',o);print(f'{P}/web/f/{out}',o.shape[1],'×',o.shape[0])
