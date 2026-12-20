from services.skill_extractor import extract_skills
from services.profile_extractor import (
    analyze_profile,
    estimate_experience,
    extract_education,
)


def test_skill_extractor_finds_known_skills():
    skills = extract_skills("Experienced in React, JavaScript and Git.")
    assert {"react", "javascript", "git"} <= set(skills)


def test_skill_extractor_prefers_longer_phrase():
    skills = extract_skills("Knowledge of REST API is required.")
    assert "rest api" in skills
    assert "rest" not in skills
    assert "api" not in skills


def test_skill_extractor_ignores_generic_words():
    skills = extract_skills("I am a motivated person with a lot of energy.")
    assert "motivated" not in skills
    assert "energy" not in skills


def test_education_detects_highest_level_first():
    levels = extract_education("BS in Information Technology. ICS 66%. Matric.")
    assert levels[0] == "Bachelor's"
    assert "Intermediate" in levels


def test_experience_from_stated_years():
    years, source = estimate_experience(
        "Software engineer with 5 years of experience in web development"
    )
    assert years == 5
    assert source == "stated in resume"


def test_experience_from_internship_months():
    years, source = estimate_experience(
        "HR Intern - Webera 3 Months\nFrontend Intern 1 Month"
    )
    assert source == "internship durations"
    assert years == 0.3


def test_profile_compares_with_job_requirements():
    profile = analyze_profile(
        "BS in Information Technology. 1 year of experience.",
        "Bachelor's degree required. 3+ years of experience.",
    )
    assert profile["education"]["status"] == "met"
    assert profile["experience"]["status"] == "not_met"