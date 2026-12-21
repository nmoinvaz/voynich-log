import sys; sys.path.insert(0,'/Users/nathan/Source/voynich-log/scripts')
from pathlib import Path
import mx; mx.setup(sys.argv[1], sys.argv[4])
import t347_design_sweep as S
T=S.T; repo=Path('.').resolve()
H=T.headers(repo); print(type(H), list(H.items())[:3] if hasattr(H,'items') else H[:3])
P=T.build(T.zl_lines(repo),'B',H); print(len(P), P[0].keys()); print({k:(v if k!='lines' else v[:2]) for k,v in P[0].items()})
L=T.zl_lines(repo); print(type(L), L[0] if isinstance(L,list) else list(L)[:1])
