import streamlit as st
from engine import R,GL,ask,check,define
F=["OWASP","NIST","DPDP","CERT-In","IT Act","GDPR","PCI DSS","ISO","CISA","CIS","RFC"]
fam=lambda r:min(F,key=lambda f:r["src"].find(f)+1 or 999)
IC={"High":"🔴","Medium":"🟠","Low":"🟡"}
T10=[("A01","Broken Access Control","Users can act outside their permissions, such as opening admin pages."),("A02","Cryptographic Failures","Sensitive data is not protected properly: plain-text passwords, no HTTPS, weak algorithms."),("A03","Injection","Untrusted input is run as code: SQL injection, XSS, command injection."),("A04","Insecure Design","Security was not considered during design, so the flaw is built in."),("A05","Security Misconfiguration","Unsafe defaults and settings: default passwords, debug mode, open buckets."),("A06","Vulnerable and Outdated Components","Using libraries and software with known, unpatched flaws."),("A07","Identification and Authentication Failures","Weak login, missing MFA, poor session handling."),("A08","Software and Data Integrity Failures","Unverified updates, insecure pipelines and unsafe deserialization."),("A09","Security Logging and Monitoring Failures","Attacks go unnoticed because nothing is logged or watched."),("A10","Server-Side Request Forgery","The server is tricked into fetching internal or attacker-chosen URLs.")]
def card(r,o=False):
    with st.expander(f"{IC[r['sev']]} {r['sev']} · {r['id']} · {r['src']}",expanded=o):
        st.markdown(f"**Rule:** {r['rule']}\n\n**Why it matters:** {r['why']}\n\n**How to fix:** {r['fix']}")
        if r.get("law"):st.caption("⚖️ Legal requirement. Check the official text or a lawyer before relying on it.")
st.set_page_config("SecGuard",page_icon="🛡️",layout="wide")
st.title("🛡️ SecGuard")
st.caption("Cybersecurity advisor based on OWASP, NIST, PCI DSS, ISO 27001 and Indian/EU cyber laws. Offline, instant, no AI model. Security guidance only, not legal advice.")
c=st.columns(5);c[0].metric("Rules",len(R));c[1].metric("Frameworks & laws",len(set(map(fam,R))));c[2].metric("Glossary terms",len(GL));c[3].metric("High severity",sum(r["sev"]=="High" for r in R));c[4].metric("Legal rules",sum(bool(r.get("law")) for r in R))
t1,t2,t3,t4=st.tabs(["Ask a question","Check a practice","Learn","Rule library"])
with t1:
    q=st.text_input("Ask anything about cybersecurity",placeholder="e.g. How should I store passwords?")
    with st.expander("Example questions"):
        st.markdown("- What is SQL injection?\n- How should I store passwords?\n- How to stop brute force login attacks?\n- Do I have to report a cyber attack in India?\n- What does the DPDP Act say about security?\n- How to reduce ransomware damage?\n- How to secure JWT tokens?\n- What is prompt injection?\n- How to secure docker containers?\n- Should I store credit card CVV?")
    if st.button("Ask") and q.strip():
        d,h=define(q),ask(q,4)
        if d and h and h[0][1]<.2:h=[]
        if not d and not h:st.info("Not covered by my rules yet. Try rephrasing.")
        for g in d:st.info(f"**{g['term']}**: {g['def']}")
        if h:
            st.success(f"Quick advice: {h[0][0]['fix']}")
            for i,(r,_) in enumerate(h):card(r,i==0)
with t2:
    q=st.text_area("Describe a practice",placeholder="e.g. We store user passwords in a text file")
    with st.expander("Example practices"):
        st.markdown("- we store passwords in a text file\n- our website runs on http only\n- we hardcode api keys in our code\n- admin accounts have no two factor authentication\n- we keep logs for only a few days\n- we do not report data breaches to the data protection board\n- debug mode is on in our production site\n- our docker containers run as root")
    if st.button("Check") and q.strip():
        t,r,s=check(q)
        if q.strip().endswith("?") or q.lower().split()[0] in("should","what","how","why","is","are","do","does","can","when","which"):st.info("That looks like a question. Try the Ask a question tab, or describe a practice like: our website runs on http only.")
        elif t is None:st.info("No matching guideline found. Try rephrasing.")
        else:
            if t=="bad":st.error(f"Insecure · {r['sev']} severity")
            else:st.success("Follows the guideline")
            card(r,True)
with t3:
    st.subheader("OWASP Top 10 (2021) at a glance")
    st.dataframe([{"Code":a,"Risk":b,"Meaning":m} for a,b,m in T10],hide_index=True)
    st.subheader("Glossary")
    w=st.text_input("Search terms",key="gs")
    L=[g for g in GL if w.lower() in (g["term"]+" "+g["def"]+" "+" ".join(g["also"])).lower()]
    st.caption(f"{len(L)} terms")
    st.dataframe([{"Term":g["term"],"Meaning":g["def"]} for g in L],hide_index=True)
with t4:
    a,b,k=st.columns(3)
    f=a.selectbox("Framework",["All"]+F);v=b.selectbox("Severity",["All","High","Medium","Low"]);w=k.text_input("Search")
    L=[r for r in R if f in("All",fam(r)) and v in("All",r["sev"]) and w.lower() in (r["rule"]+r["src"]+r["fix"]+r["why"]).lower()]
    st.caption(f"{len(L)} rules")
    st.dataframe([{"ID":r["id"],"Source":r["src"],"Severity":r["sev"],"Rule":r["rule"],"Why it matters":r["why"],"Fix":r["fix"]} for r in L],hide_index=True)
