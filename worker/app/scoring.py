import re


def calculate_score(resume_text: str, job_description: str) -> float:
    resume_words = set(re.findall(r"\w+", resume_text.lower()))
    job_words = set(re.findall(r"\w+", job_description.lower()))
    if not job_words:
        return 0.0
    matches = resume_words.intersection(job_words)
    return round((len(matches) / len(job_words)) * 100, 2)
