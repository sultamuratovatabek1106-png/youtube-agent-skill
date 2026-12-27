import sys
def sub(fn,prs):
    s=open(fn).read()
    for a,b in prs:
        assert s.count(a)>=1,(fn,a); s=s.replace(a,b)
    open(fn,'w').write(s)
