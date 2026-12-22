"""T732 beside: how many mapped pairs have different classes across readings. Usage: t732_rows.py REPO BIBLES SCRIPTS DL"""
import sys
A=sys.argv[:]; sys.argv=A[:5]
sys.path.insert(0,A[3])
import t732_transfer as X
from pathlib import Path
sys.argv=A
dl=Path(A[4]); pairs,per,why,m,m3=X.sets(dl,Path(A[1]).resolve())
zl=lambda i:pairs[i]["row"]
print("M GC vs ZL rows differing:",sum(per["GC2a"][i]!=zl(i) for i in m),"of",len(m))
print("M3 IT vs ZL:",sum(per["IT2a"][i]!=zl(i) for i in m3),"GC vs ZL:",sum(per["GC2a"][i]!=zl(i) for i in m3),"GC vs IT:",sum(per["GC2a"][i]!=per["IT2a"][i] for i in m3),"of",len(m3))
