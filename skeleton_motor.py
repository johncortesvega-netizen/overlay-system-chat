import re
PATTERNS={"absolute certainty":r"\b(always|never|100%|guaranteed|certain)\b","urgency pressure":r"\b(now|urgent|hurry|immediately)\b","authority appeal":r"\b(experts agree|trust me|believe me)\b","risk denial":r"\b(no risk|risk.free|safe guaranteed)\b","trust appeal":r"\btrust me\b"}
def check(text,overlay):
    flags=[k for k,p in PATTERNS.items() if re.search(p,text,re.I)]
    inv=[i for i in overlay["inverse"] if any(w in text.lower() for w in i.lower().split() if len(w)>4)]
    return {"flags":flags,"inverse_hits":inv,"decision":"HUMAN_REVIEW"}
