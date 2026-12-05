"""SkillHub backend: run with  python3 -m uvicorn main:app --reload --port 8000"""
import re
from datetime import date, timedelta

import numpy as np
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ---------------------------------------------------------------- data
def d(n):  # deadline n days from today
    return (date.today() + timedelta(days=n)).isoformat()

def O(id, type, title, org, desc, skills, min_year, branches, days, loc):
    return dict(id=id, type=type, title=title, organization=org, description=desc,
                required_skills=skills, min_year=min_year, branches=branches,
                deadline=d(days), location=loc, link="https://example.com/apply")

ALL = ["CSE", "IT", "AI", "ECE", "Mech", "Commerce", "Design"]
OPPS = [
 O("INT-001","internship","Machine Learning Intern","Sample Tech Labs","Work on NLP models, data cleaning and model evaluation for a chatbot product.",["python","machine learning","pandas","nlp"],2,["CSE","IT","AI"],12,"Remote"),
 O("INT-002","internship","Frontend Developer Intern","Sample Web Studio","Build responsive web interfaces and dashboards with modern JavaScript frameworks.",["javascript","react","html","css"],1,["CSE","IT","AI","ECE"],2,"Bengaluru"),
 O("INT-003","internship","UI/UX Design Intern","Sample Design Co","Design mobile app screens, prototypes and user flows; run small usability tests.",["figma","ui design","user research","prototyping"],1,["Design","CSE","IT"],20,"Remote"),
 O("INT-004","internship","Data Analyst Intern","Sample Analytics","Analyse business data with SQL and Excel, build charts and weekly reports.",["sql","excel","data analysis","python"],2,["CSE","IT","AI","Commerce"],30,"Hyderabad"),
 O("INT-005","internship","Backend Engineering Intern","Sample Cloud Inc","Develop REST APIs and database services using Python and FastAPI.",["python","fastapi","sql","git"],2,["CSE","IT"],8,"Pune"),
 O("INT-006","internship","Finance Research Intern","Sample Capital","Support equity research with financial modelling, Excel and market reports.",["excel","finance","communication","data analysis"],2,["Commerce"],25,"Mumbai"),
 O("INT-007","internship","Embedded Systems Intern","Sample Robotics","Program microcontrollers and sensors for small robotics projects.",["c","embedded","arduino","electronics"],2,["ECE","Mech","CSE"],-3,"Chennai"),
 O("EVT-001","event","National AI Hackathon","Sample Univ Club","36-hour hackathon on applied AI. Teams build and demo a working prototype.",["python","machine learning","teamwork","git"],1,["CSE","IT","AI","ECE"],5,"Online"),
 O("EVT-002","event","Design Sprint Workshop","Sample Design Co","Two-day workshop on rapid prototyping and user research for beginners.",["figma","prototyping","user research"],1,["Design","CSE","IT","Commerce"],15,"Delhi"),
 O("EVT-003","event","Web Dev Bootcamp","Sample Coding Club","Weekend bootcamp on HTML, CSS, JavaScript and React with a mini project.",["html","css","javascript","react"],1,["CSE","IT","AI","ECE","Mech"],10,"Online"),
 O("EVT-004","event","Startup Pitch Competition","Sample E-Cell","Pitch your startup idea to investors. Needs business thinking and presentation skills.",["communication","leadership","finance","presentation"],1,ALL,40,"Kolkata"),
 O("SCH-001","scholarship","Women in Tech Scholarship","Sample Foundation","Financial support for students pursuing computing degrees with strong projects.",["python","projects","leadership"],1,["CSE","IT","AI","ECE"],18,"India"),
 O("SCH-002","scholarship","Merit Scholarship for Engineering","Sample Trust","Merit-based scholarship for engineering students with strong academics and community work.",["academics","leadership","teamwork"],1,["CSE","IT","AI","ECE","Mech"],3,"India"),
 O("SCH-003","scholarship","Creative Design Grant","Sample Arts Council","Grant for design students with a portfolio showing UI, graphics or product design.",["figma","ui design","portfolio","creativity"],1,["Design","CSE","IT"],35,"India"),
 O("SCH-004","scholarship","Commerce Excellence Award","Sample Finance Board","Award for commerce students excelling in finance, accounting and analytics.",["finance","excel","accounting","data analysis"],1,["Commerce"],22,"India"),
 # ---- more internships ----
 O("INT-008","internship","Android App Developer Intern","Sample Mobile Labs","Build and test features for an Android app used by college students, working with Flutter and Android tools.",["android","flutter","git","ui design"],2,["CSE","IT","AI"],14,"Bengaluru"),
 O("INT-009","internship","Deep Learning Research Intern","Sample AI Institute","Assist researchers in training deep learning models for image and text tasks and writing experiment reports.",["python","deep learning","numpy","machine learning"],3,["CSE","AI","IT"],28,"Remote"),
 O("INT-010","internship","Full Stack Developer Intern","Sample Startup Hub","Work on both frontend and backend of a small web product using React, Node and MongoDB.",["react","node","mongodb","javascript"],2,["CSE","IT","AI"],9,"Remote"),
 O("INT-011","internship","Business Intelligence Intern","Sample Retail Group","Create dashboards in Power BI and Tableau to help managers track sales and customer trends.",["power bi","tableau","sql","excel"],2,["CSE","IT","Commerce","AI"],21,"Gurugram"),
 O("INT-012","internship","DevOps Intern","Sample Cloud Inc","Help automate deployments with Docker and Linux servers and monitor application health.",["docker","linux","git","python"],3,["CSE","IT"],17,"Pune"),
 O("INT-013","internship","Graphic and Brand Design Intern","Sample Media House","Create social media creatives, posters and brand assets and maintain a consistent visual style.",["figma","creativity","portfolio","communication"],1,["Design","Commerce"],11,"Mumbai"),
 O("INT-014","internship","Robotics Intern","Sample Robotics","Assemble and program small autonomous robots using Arduino and sensors, and document test results.",["robotics","arduino","c++","electronics"],2,["ECE","Mech","CSE"],26,"Chennai"),
 O("INT-015","internship","Accounting and Audit Intern","Sample Audit Partners","Assist the audit team with ledgers, reconciliations and Excel based reports for small business clients.",["accounting","excel","finance","communication"],2,["Commerce"],19,"Delhi"),
 O("INT-016","internship","Content and Community Intern","Sample EdTech","Write posts and run community events for student learners, and report engagement numbers every week.",["communication","creativity","presentation","teamwork"],1,ALL,6,"Remote"),
 O("INT-017","internship","Python Automation Intern","Sample Ops Tech","Write Python scripts to clean data, automate reports and connect small internal tools.",["python","pandas","git","sql"],1,["CSE","IT","AI","ECE","Commerce"],33,"Remote"),
 # ---- more events ----
 O("EVT-005","event","Women in Engineering Meetup","Sample Tech Community","Evening talks and networking with engineers about careers, internships and mentoring.",["communication","leadership","teamwork"],1,ALL,4,"Bengaluru"),
 O("EVT-006","event","Data Science Workshop","Sample Analytics","Hands-on one-day workshop on cleaning data with pandas and building a simple prediction model.",["python","pandas","machine learning","data analysis"],1,["CSE","IT","AI","Commerce"],7,"Online"),
 O("EVT-007","event","Cloud and DevOps Conference","Sample Cloud Inc","Talks and labs on Docker, Linux and deploying applications to the cloud.",["docker","linux","git"],2,["CSE","IT"],38,"Hyderabad"),
 O("EVT-008","event","Mobile App Hackathon","Sample Mobile Labs","24-hour hackathon to design and build a working mobile app with Flutter or Android.",["flutter","android","ui design","teamwork"],1,["CSE","IT","AI","Design"],13,"Pune"),
 O("EVT-009","event","Robotics Challenge","Sample Eng College","Inter-college contest where teams build an Arduino robot to complete an obstacle course.",["robotics","arduino","electronics","teamwork"],1,["ECE","Mech","CSE"],24,"Chennai"),
 O("EVT-010","event","Public Speaking and Debate Championship","Sample Univ Union","Competition that tests clear communication, persuasion and structured argument.",["communication","presentation","leadership"],1,ALL,16,"Delhi"),
 O("EVT-011","event","Case Study Competition in Finance","Sample Finance Board","Teams analyse a company case and present investment recommendations to a panel.",["finance","excel","presentation","data analysis"],1,["Commerce","CSE","IT"],29,"Mumbai"),
 O("EVT-012","event","UX Design Jam","Sample Design Co","Weekend jam to redesign a real app experience, with feedback from working designers.",["figma","ux","user research","prototyping"],1,["Design","CSE","IT"],8,"Online"),
 O("EVT-013","event","Open Source Contribution Day","Sample Coding Club","Learn Git and make your first open source contribution with help from mentors.",["git","python","javascript","teamwork"],1,["CSE","IT","AI","ECE"],1,"Online"),
 O("EVT-014","event","Deep Learning Summer School","Sample AI Institute","Intensive lectures and labs on neural networks, with projects in Python.",["deep learning","python","numpy","machine learning"],3,["CSE","AI","IT"],45,"Remote"),
 # ---- more scholarships ----
 O("SCH-005","scholarship","First Generation Learner Scholarship","Sample Foundation","Support for first generation college students with good academics and a clear plan for their career.",["academics","leadership","communication"],1,ALL,27,"India"),
 O("SCH-006","scholarship","AI and Data Science Merit Award","Sample AI Institute","Award for students with strong projects in machine learning, data analysis or Python.",["python","machine learning","projects","data analysis"],2,["CSE","AI","IT"],31,"India"),
 O("SCH-007","scholarship","Women in STEM Leadership Grant","Sample Trust","Grant for women in engineering and science who show leadership and community involvement.",["leadership","teamwork","academics","projects"],1,["CSE","IT","AI","ECE","Mech"],6,"India"),
 O("SCH-008","scholarship","Robotics Innovation Scholarship","Sample Robotics","Funding for students building robotics or embedded projects with a short project report.",["robotics","arduino","embedded","projects"],1,["ECE","Mech","CSE"],42,"India"),
 O("SCH-009","scholarship","Open Source Developer Fellowship","Sample Coding Club","Fellowship for students who contribute to open source projects and share what they learn.",["git","python","javascript","projects"],1,["CSE","IT","AI"],23,"India"),
 O("SCH-010","scholarship","Community Service Scholarship","Sample Trust","Awarded to students who volunteer regularly and show teamwork and leadership in community work.",["teamwork","leadership","communication"],1,ALL,2,"India"),
 O("SCH-011","scholarship","Entrepreneurship Seed Grant","Sample E-Cell","Small grant for student founders with a business idea and a prototype or pitch.",["leadership","presentation","finance","creativity"],1,ALL,36,"India"),
 O("SCH-012","scholarship","Cloud Computing Scholarship","Sample Cloud Inc","Scholarship with cloud credits for students learning Linux, Docker and deployment.",["linux","docker","python","git"],2,["CSE","IT"],32,"India"),
 O("SCH-013","scholarship","Design Excellence Fellowship","Sample Arts Council","Fellowship for designers with a strong portfolio in UI, branding or product design.",["figma","portfolio","creativity","ux"],1,["Design","CSE","IT"],15,"India"),
 O("SCH-014","scholarship","Excellence in Accounting Award","Sample Audit Partners","Award for commerce students with high marks in accounting, finance and Excel based analysis.",["accounting","finance","excel","academics"],1,["Commerce"],20,"India"),]

# ---------------------------------------------------------------- parser (Step 3)
SKILLS = ["python","java","c","c++","c#","javascript","typescript","html","css","react","node","sql","mongodb","git",
 "fastapi","flask","django","machine learning","deep learning","nlp","pandas","numpy","data analysis","excel",
 "power bi","tableau","figma","ui design","ux","user research","prototyping","portfolio","creativity","arduino",
 "embedded","electronics","robotics","finance","accounting","communication","leadership","teamwork",
 "presentation","projects","academics","android","flutter","docker","linux"]  # expand to ~300
SYN = {"chatbot":"nlp","ml":"machine learning","ai":"machine learning","analytics":"data analysis",
       "statistics":"data analysis","club":"teamwork","captain":"leadership","president":"leadership"}

def extract_skills(text: str):
    t = text.lower()
    found = {s for s in SKILLS
             if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", t)}
    for k, v in SYN.items():
        if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", t):
            found.add(v)
    return sorted(found)

# ---------------------------------------------------------------- embeddings
def opp_text(o):
    return f"{o['title']}. {o['description']} Skills: {', '.join(o['required_skills'])}"

try:
    from sentence_transformers import SentenceTransformer
    _model = SentenceTransformer("all-MiniLM-L6-v2")
    def embed(texts):
        return np.asarray(_model.encode(texts, normalize_embeddings=True))
    MODE = "sentence-transformers"
except Exception as e:  # fallback so the demo never dies
    print("sentence-transformers unavailable, using TF-IDF fallback:", e)
    from sklearn.feature_extraction.text import TfidfVectorizer
    _tf = TfidfVectorizer(stop_words="english").fit([opp_text(o) for o in OPPS] + [" ".join(SKILLS)])
    def embed(texts):
        m = _tf.transform(texts).toarray()
        n = np.linalg.norm(m, axis=1, keepdims=True); n[n == 0] = 1
        return m / n
    MODE = "tfidf-fallback"

OPP_VECS = embed([opp_text(o) for o in OPPS])   # computed once at startup

# ---------------------------------------------------------------- API
app = FastAPI(title="SkillHub")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Profile(BaseModel):
    skills: list[str] = []
    text: str = ""
    year: int = 1
    branch: str = "CSE"

@app.get("/")
def health():
    return {"status": "ok", "mode": MODE, "opportunities": len(OPPS)}

@app.post("/match")
def match(p: Profile):
    skills = sorted({s.lower().strip() for s in p.skills} | set(extract_skills(p.text)))
    profile_text = " ".join(skills) + ". " + p.text
    pvec = embed([profile_text])[0]
    sims = OPP_VECS @ pvec

    lines = [l.strip() for l in re.split(r"[.\n]+", p.text) if len(l.strip()) > 8]
    lvecs = embed(lines) if lines else None

    out = []
    for i, o in enumerate(OPPS):
        req, have = o["required_skills"], set(skills)
        matched = [s for s in req if s in have]
        missing = [s for s in req if s not in have]
        overlap = len(matched) / max(len(req), 1)
        eligible = p.year >= o["min_year"] and p.branch in o["branches"]
        sem = min(1.0, max(0.0, float(sims[i])) * 1.6)
        score = (0.55 * sem + 0.45 * overlap) * 100
        if not eligible:
            score *= 0.6

        evidence, best = "", 0.0
        if lvecs is not None:
            ls = lvecs @ OPP_VECS[i]
            j = int(np.argmax(ls)); best = float(ls[j])
            if best > 0.25: evidence = lines[j]

        reason = (f"You already have {', '.join(matched[:3])} which this {o['type']} asks for."
                  if matched else "No direct skill overlap yet, but your background may still be relevant.")
        if evidence: reason += f' Your experience "{evidence[:90]}" is closely related.'
        reason += (f" To strengthen your fit, learn: {', '.join(missing[:2])}." if missing
                   else " You meet all listed skills.")
        if not eligible:
            reason += f" Note: eligibility is for year {o['min_year']}+ in {'/'.join(o['branches'])}."

        out.append({**o, "score": round(score, 1), "matched": matched, "missing": missing,
                    "evidence": evidence, "reason": reason, "eligible": eligible})
    return sorted(out, key=lambda r: r["score"], reverse=True)