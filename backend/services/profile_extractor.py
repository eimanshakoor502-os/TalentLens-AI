import re
from datetime import datetime

LEVEL_RANK = {
    "Matric": 1,
    "Intermediate": 2,
    "Bachelor's": 3,
    "Master's": 4,
    "PhD": 5,
}

LEVEL_PATTERNS = {
    "PhD": re.compile(r"\b(?:ph\.?\s?d|doctorate|doctoral)\b"),
    "Master's": re.compile(
        r"\b(?:masters?\s+(?:degree|of|in)|master['’]s|masters|m\.?sc|mba"
        r"|m\.?phil|mca|ms\s+(?:in|of|degree))\b"
    ),
    "Bachelor's": re.compile(
        r"\b(?:bachelor['’]?s?|undergraduate|b\.?sc|bs(?:cs|it|se)"
        r"|bs\s+(?:in|degree|of)|b\.?tech|bba|b\.?com|bcs)\b"
    ),
    "Intermediate": re.compile(
        r"\b(?:f\.?sc|ics|i\.?com|hssc|higher secondary|a[- ]levels?)\b"
    ),
    "Matric": re.compile(
        r"\b(?:matric|matriculation|ssc|o[- ]levels?"
        r"|secondary school certificate)\b"
    ),
}

# Lines containing these words are education lines, not work experience
EDUCATION_WORDS = (
    "school", "college", "university", "bachelor", "master", "education",
    "cgpa", "gpa", "degree", "semester", "diploma", "matric",
    "intermediate", "institute",
)

WORK_WORDS = ("intern", "employ", "job", "position", "worked", "work experience")

YEARS_RE = re.compile(
    r"(\d{1,2})\s*(?:\+|-|–|to)?\s*(?:\d{1,2})?\s*\+?\s*(?:years?|yrs?)\b"
)
MONTHS_RE = re.compile(r"(\d{1,2})\s*months?\b")
RANGE_RE = re.compile(
    r"((?:19|20)\d{2})\s*(?:-|–|—|to)\s*"
    r"(?:[a-z]{3,9}\.?\s+|\d{1,2}/)?"
    r"((?:19|20)\d{2}|present|current|now)"
)


def extract_education(text):
    lower = text.lower()
    found = [
        level for level, pattern in LEVEL_PATTERNS.items()
        if pattern.search(lower)
    ]
    return sorted(found, key=lambda lvl: LEVEL_RANK[lvl], reverse=True)


def education_status(resume_levels, job_levels):
    if not job_levels:
        return "no_requirement", None
    required = min(job_levels, key=lambda lvl: LEVEL_RANK[lvl])
    if not resume_levels:
        return "not_detected", required
    if LEVEL_RANK[resume_levels[0]] >= LEVEL_RANK[required]:
        return "met", required
    return "not_met", required


def split_segments(text):
    return re.split(r"[\n;]|\.\s", text)


def years_mentioned(text):
    values = []
    for segment in split_segments(text.lower()):
        if "experience" not in segment:
            continue
        for match in YEARS_RE.finditer(segment):
            number = int(match.group(1))
            if 0 < number <= 40:
                values.append(number)
    return values


def years_from_date_ranges(text):
    current_year = datetime.now().year
    intervals = []

    for line in text.lower().split("\n"):
        if any(word in line for word in EDUCATION_WORDS):
            continue
        for match in RANGE_RE.finditer(line):
            start = int(match.group(1))
            end_text = match.group(2)
            end = current_year if not end_text.isdigit() else int(end_text)
            if start >= 1970 and end >= start and end - start <= 40:
                intervals.append([start, end])

    intervals.sort()
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])

    return sum(end - start for start, end in merged)


def months_from_internships(text):
    total = 0
    for line in text.lower().split("\n"):
        if not any(word in line for word in WORK_WORDS):
            continue
        for match in MONTHS_RE.finditer(line):
            total += int(match.group(1))
    return total


def estimate_experience(text):
    stated = years_mentioned(text)
    candidates = {
        "stated in resume": max(stated) if stated else 0,
        "date ranges": years_from_date_ranges(text),
        "internship durations": months_from_internships(text) / 12,
    }

    source, years = max(candidates.items(), key=lambda item: item[1])
    if years <= 0:
        return 0.0, None
    return round(years, 1), source


def analyze_profile(resume_text, job_description):
    resume_levels = extract_education(resume_text)
    job_levels = extract_education(job_description)
    edu_status, required_level = education_status(resume_levels, job_levels)

    estimated_years, source = estimate_experience(resume_text)
    job_years = years_mentioned(job_description)
    required_years = max(job_years) if job_years else None

    if required_years is None:
        exp_status = "no_requirement"
    elif estimated_years >= required_years:
        exp_status = "met"
    else:
        exp_status = "not_met"

    return {
        "education": {
            "highest_level": resume_levels[0] if resume_levels else None,
            "required_level": required_level,
            "status": edu_status,
        },
        "experience": {
            "estimated_years": estimated_years,
            "required_years": required_years,
            "source": source,
            "status": exp_status,
        },
    }