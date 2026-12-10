import streamlit as st
from engine import R,ask,check
F=["OWASP","NIST","DPDP","CERT-In","IT Act","GDPR"]
fam=lambda r:min(F,key=lambda f:r["src"].find(f)+1 or 999)
st.set_page_config("SecGuard",page_icon="🛡️",layout="wide")
st.title("🛡️ SecGuard")
st.caption("Cybersecurity advisor based on OWASP, NIST and Indian/EU cyber laws. Offline, instant, no AI model. Security guidance only, not legal advice.")
c=st.columns(4);c[0].metric("Rules",len(R));c[1].metric("Frameworks",len(set(map(fam,R))));c[2].metric("High severity",sum(r["sev"]=="High" for r in R));c[3].metric("Legal rules",sum(bool(r.get("law")) for r in R))
t1,t2,t3=st.tabs(["Ask a question","Check a practice","Rule library"])
with t1:
    q=st.text_input("Ask anything about cybersecurity",placeholder="e.g. How should I store passwords?")
    if st.button("Ask") and q.strip():
        h=ask(q)
        if not h:st.info("Not covered by my rules yet. Try rephrasing.")
        else:
            st.success(h[0][0]["fix"])
            st.table({"Rule":[r["rule"] for r,_ in h],"Source":[r["src"] for r,_ in h],"Fix":[r["fix"] for r,_ in h],"Severity":[r["sev"] for r,_ in h]})
            if any(r.get("law") for r,_ in h):st.caption("⚖️ Includes legal requirements. Check the official text or a lawyer before relying on them.")
with t2:
    q=st.text_area("Describe a practice",placeholder="e.g. We store user passwords in a text file")
    if st.button("Check") and q.strip():
        t,r,s=check(q)
        if q.strip().endswith("?") or q.lower().split()[0] in("should","what","how","why","is","are","do","does","can","when","which"):st.info("That looks like a question. Try the Ask a question tab, or describe a practice like: our website runs on http only.")
        elif t is None:st.info("No matching guideline found. Try rephrasing.")
        else:
            if t=="bad":st.error(f"Insecure · {r['sev']} severity")
            else:st.success("Follows the guideline")
            st.table({"Rule":[r["rule"]],"Source":[r["src"]],"Fix":[r["fix"]]})
            if r.get("law"):st.caption("⚖️ Legal requirement. Check the official text or a lawyer before relying on it.")
with t3:
    a,b,k=st.columns(3)
    f=a.selectbox("Framework",["All"]+F);v=b.selectbox("Severity",["All","High","Medium","Low"]);w=k.text_input("Search")
    L=[r for r in R if f in("All",fam(r)) and v in("All",r["sev"]) and w.lower() in (r["rule"]+r["src"]+r["fix"]).lower()]
    st.caption(f"{len(L)} rules")
    st.dataframe([{"ID":r["id"],"Source":r["src"],"Severity":r["sev"],"Rule":r["rule"],"Fix":r["fix"]} for r in L],use_container_width=True,hide_index=True)