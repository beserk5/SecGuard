import json,re,numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer,ENGLISH_STOP_WORDS as S
S=S-{"no","not","never","without","none","nothing","any","every","nobody","anyone","all","only","cannot"}
NG=set("no not never without nobody none nothing cannot".split())
def tok(t):return [re.sub(r"(ation|ions|ion|ing|ed|es|s)$","",x) if len(x)>4 else x for x in re.findall(r"[a-z0-9]+",t.lower()) if x not in S]
R=json.load(open("rules.json"));GL=json.load(open("glossary.json"))
X=[(i,t,s) for i,r in enumerate(R) for t in("bad","good") for s in r[t]]
RI=np.array([x[0] for x in X]);TY=np.array([x[1]=="good" for x in X])
B=[np.where((RI==i)&~TY)[0] for i in range(len(R))];G=[np.where((RI==i)&TY)[0] for i in range(len(R))]
A=[x[2] for x in X]
GD=[" ".join([g["term"]]+g["also"]+[g["def"]]) for g in GL]
D=[" ".join([r["src"],r["rule"],r["fix"],r.get("kw","")]+r["bad"]+r["good"]) for r in R]
KD=[" ".join([r["src"],r["rule"],r.get("kw","")]) for r in R]
V=TfidfVectorizer(tokenizer=tok,lowercase=False,token_pattern=None,ngram_range=(1,2),sublinear_tf=True).fit(D+A+GD)
C=TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),sublinear_tf=True).fit(D+A+GD)
GV,GC=V.transform(GD),C.transform(GD)
EV,EC,MV,MC,KV,KC=V.transform(A),C.transform(A),V.transform(D),C.transform(D),V.transform(KD),C.transform(KD)
def sims(q,a,b):return .7*(a@V.transform([q]).T).toarray().ravel()+.3*(b@C.transform([q]).T).toarray().ravel()
def ask(q,k=3,th=.1):
    s=sims(q,MV,MC);return [(R[j],float(s[j])) for j in s.argsort()[::-1][:k] if s[j]>=th]
def check(q,th=.3):
    s,k=sims(q,EV,EC),sims(q,KV,KC)
    n=sum(w in NG for w in re.findall(r"[a-z]+",q.lower()))
    sc=[max(s[B[i]].max(),s[G[i]].max())+k[i] for i in range(len(R))]
    i=int(np.argmax(sc))
    if sc[i]<th:return None,None,sc[i]
    return ("bad" if s[B[i]].max()+.1*n>=s[G[i]].max() else "good"),R[i],sc[i]
def define(q,k=2):
    ql=q.lower();h=[]
    for g in GL:
        for a in g["also"]:
            if re.search(r"(?<![a-z0-9])"+re.escape(a)+r"(?![a-z0-9])",ql):h.append((len(a),g));break
    if h:return [g for _,g in sorted(h,key=lambda x:-x[0])[:k]]
    if re.match(r"\s*(what|define|explain|meaning)",ql):
        s=sims(q,GV,GC);i=int(s.argmax())
        if s[i]>=.25:return [GL[i]]
    return []
