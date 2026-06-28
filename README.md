# AI-Based Placement Preparation System

This is a working final-year research prototype for an AI-based placement preparation platform. It includes student registration, login, aptitude/reasoning/technical/coding assessments, explanations, resume analysis, mock interview feedback, placement readiness scoring, personalized recommendations, and skill-matched job alerts.

## How to Run

1. Open this folder in a terminal.
2. Run:

```powershell
python app.py
```

3. Open:

```text
http://127.0.0.1:8000
```

## Main Modules

- Student authentication
- Topic-wise aptitude, reasoning, technical, and beginner coding learning modules
- Module explanations, examples, practice questions, and answer feedback
- Locked module progression so students learn one topic before moving to the next
- Final practice tests after completing subject modules
- AI-style resume keyword and structure analysis
- AI-style mock interview scoring and feedback
- Placement readiness score
- Personalized improvement recommendations
- Skill-based job opportunity matching

## Important Note About Real-Time Jobs

AI does not automatically know every new job as soon as it is published. A real production system needs one of these data sources:

- Official company career APIs
- Approved job-board APIs
- RSS feeds or email alert integrations
- Scheduled web crawling only where websites allow it

This prototype includes a backend job-alert module and demo job feed. It is designed so real APIs can be connected later.

## Suggested Research Title

AI-Based Placement Preparation System for Personalized Student Employability Enhancement

## Technology Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python HTTP server
- Database: SQLite
- AI Logic: Rule-based NLP scoring, keyword matching, performance analytics, and recommendation generation
