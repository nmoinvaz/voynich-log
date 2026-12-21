import random
random.seed(1)
def respace(n):
    i=0; out=[]
    while i<n:
        if i==n-1 or random.random()<17/36:
            out.append(1); i+=1
        else:
            out.append(2); i+=2
    return out
for L in (8,11,15,40,10**6):
    toks=0; letters=0
    reps = max(1, 2_000_000//L)
    for _ in range(reps):
        o=respace(L); toks+=len(o); letters+=sum(o)
    print(L, round(letters/toks,4), "letters for 38000 tokens:", round(38000*letters/toks))
print("55/36 =", 55/36, "38000*55/36 =", 38000*55/36)
