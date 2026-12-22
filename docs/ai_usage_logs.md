# AI Usage and Judgment Log

## Project: Zippto Night Owl

### Objective
Document how generative AI assisted the analysis, how its
recommendations were validated, and where human judgment
was necessary.

### AI Tools Used
- OpenAI ChatGPT / Codex

## Entry 01 — Project Setup

**Date:** 21 December 2026

**Task:** Establish a reproducible Python analytics environment.

**AI Assistance:**
- Recommended Python, DuckDB and statistical libraries.
- Suggested a modular project structure.
- Assisted with Git configuration and dependency management.

**Human Validation:**
- Verified the Python executable and virtual environment.
- Confirmed successful library imports.
- Checked dependency compatibility using pip check.
- Verified tracked files using Git commands.

**AI Mistake Identified:**
AI initially assumed the dataset files were untracked based
on an earlier Git status. After creating .gitignore, the
expected Git status did not match the actual result.

**Correction:**
Used git ls-files and git check-ignore to investigate.
Confirmed that the dataset was already tracked.
Removed it from Git tracking using git rm --cached
while preserving the local files.

**Learning:**
Git ignore rules do not automatically untrack previously
committed files. AI-generated expectations must be checked
against actual command outputs.

---

## Future Analysis Entries

Each subsequent entry will document:

- Task
- AI recommendation
- Validation method
- Findings
- Errors or limitations
- Final human decision