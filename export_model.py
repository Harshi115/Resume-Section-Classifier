"""Export the reproducible heading model as browser-friendly JSON."""
import json
from pathlib import Path
from classifier import ResumeSectionClassifier
m=ResumeSectionClassifier()
v,s=m.model.steps[0][1],m.model.steps[1][1]
def rounded(a): return a.round(8).tolist()
data={"aliases":m.aliases,"grams":v.get_feature_names_out().tolist(),"idf":rounded(v.idf_),"classes":s.classes_.tolist(),"coef":rounded(s.coef_),"intercept":rounded(s.intercept_)}
Path(__file__).with_name("web").joinpath("model.json").write_text(json.dumps(data,separators=(",",":")),encoding="utf-8")
