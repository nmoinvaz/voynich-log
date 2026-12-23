import json,sys,re
def walk(a,b,p,out):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),p
        for k in a: walk(a[k],b[k],p+"."+k,out)
    elif isinstance(a,list):
        assert len(a)==len(b),p
        for i,(x,y) in enumerate(zip(a,b)): walk(x,y,p+f"[{i}]",out)
    else: out.append((p,a,b))
o=[];walk(json.load(open("results/t528/score.json")),json.load(open("results/t1067/replay/score.json")),"",o)
d=[(p,a,b) for p,a,b in o if a!=b]
num=[abs(a-b)/max(abs(a),abs(b)) for p,a,b in d if isinstance(a,float)]
print(len(o),"values;",len(d),"differ; max relative",max(num),"max abs",max(abs(a-b) for p,a,b in d))
print([p for p,a,b in d if not isinstance(a,float)])
print([p for p,a,b in d if re.search(r"\.p$|\.p\.",p)])
