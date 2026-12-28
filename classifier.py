"""Portfolio demo: transparent resume section detection, not candidate scoring."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from difflib import SequenceMatcher
import re
import unicodedata
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

# Handwritten heading examples, not the missing notebook training dataset.
HEADINGS = {
    "Summary": ["summary","profile","professional summary","career summary","about me","objective","career objective","personal statement","professional profile","overview"],
    "Education": ["education","academic background","academics","academic qualifications","educational qualifications","qualifications","educational background","education and training","academic history"],
    "Experience": ["experience","work experience","professional experience","employment history","employment","career history","work history","internship","internships","professional employment","relevant experience","work experience and internships"],
    "Skills": ["skills","technical skills","technical expertise","core competencies","competencies","technology stack","tech stack","programming languages","tools and technologies","skills and technologies","technical proficiency","key skills","areas of expertise"],
    "Projects": ["projects","personal projects","academic projects","selected projects","project experience","portfolio","research projects","key projects","project work"],
    "Certifications": ["certifications","certificates","certification","professional certifications","courses and certifications","licenses and certifications","training and certification","training","online courses","courses"],
    "Achievements": ["achievements","awards","honors","honours","awards and honors","accomplishments","recognition","publications","research publications"],
    "Languages": ["languages","language proficiency","spoken languages","linguistic skills","language skills"],
    "Activities": ["activities","interests","hobbies","volunteering","volunteer experience","extracurricular activities","leadership","community involvement","activities and interests"],
    "Contact": ["contact","contact information","personal information","contact details","personal details"],
}
LABELS = ["Unclassified", *HEADINGS]
MAX_TEXT = 100_000


def normalize_heading(value):
    text=unicodedata.normalize("NFKC",value).casefold().strip()
    text=re.sub(r"^[\s#•\-–—]+","",text)
    text=text.replace("&"," and ")
    text=re.sub(r"[^\w\s]"," ",text)
    return " ".join(text.split())


@dataclass
class Section:
    section: str
    heading: str
    content: str
    method: str
    start_line: int


class ResumeSectionClassifier:
    """Exact heading aliases + conservative SVM suggestions from example headings."""
    def __init__(self):
        self.aliases={normalize_heading(h):label for label,headings in HEADINGS.items() for h in headings}
        self.model=make_pipeline(TfidfVectorizer(analyzer="char_wb",ngram_range=(2,5),sublinear_tf=True),
                                 LinearSVC(random_state=42,C=2.0))
        self.model.fit(list(self.aliases),list(self.aliases.values()))

    def identify(self, line):
        stripped=line.strip()
        if not stripped or len(stripped)>180 or stripped.startswith(("•","- ","– ","— ")):
            return None
        # A colon enables inline sections such as "Skills: Python, Java".
        match=re.match(r"^(.{1,65}?)\s*:\s*(.*)$",stripped)
        heading, inline=(match.group(1),match.group(2)) if match else (stripped,"")
        heading=heading.strip(" #\t—–")
        key=normalize_heading(heading)
        if key in self.aliases:
            return self.aliases[key],heading,inline,"Exact heading"
        # Be conservative: never convert ordinary prose, bullets, email or dates into headings.
        if (len(heading)>48 or len(key.split())>5 or not key or re.search(r"[\d@./!?]",heading)
            or (not match and not (heading.istitle() or heading.isupper()))):
            return None
        predicted=self.model.predict([key])[0]
        nearest=max((SequenceMatcher(None,key,alias).ratio() for alias,label in self.aliases.items() if label==predicted),default=0.0)
        scores=self.model.decision_function([key])[0]
        ranked=sorted(scores,reverse=True)
        margin=float(ranked[0]-ranked[1])
        if nearest>=.78 and margin>=.15:
            return str(predicted),heading,inline,"Suggested heading (SVM)"
        return None

    def classify(self,text):
        if len(text)>MAX_TEXT:
            raise ValueError("Use a resume under 100,000 text characters.")
        sections=[]
        label,heading,method,start="Unclassified","Before first section","Unclassified text",1
        content=[]
        def flush():
            if content or label!="Unclassified":
                sections.append(asdict(Section(label,heading,"\n".join(content).strip(),method,start)))
        for lineno,line in enumerate(text.splitlines(),1):
            detected=self.identify(line)
            if detected:
                flush()
                label,heading,inline,method=detected
                start=lineno
                content=[inline] if inline else []
            else:
                if line.strip() or content:
                    content.append(line.rstrip())
        flush()
        return sections


def to_markdown(rows):
    return "\n\n".join("## "+str(r["section"])+"\n"+str(r.get("content","")) for r in rows)
