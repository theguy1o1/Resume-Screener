"""All words the user can read. Written to ASD-STE100 rules, grade 8 level.
Keep sentences short. Use one word for one meaning. Use the active voice."""

APP_TITLE = "Resume Screener"
APP_SUBTITLE = "Find the best people for a job. Follow the three steps."

STEP_JOB = "Step 1. Job description"
STEP_RESUMES = "Step 2. Resumes"
STEP_RESULTS = "Step 3. Results"

JOB_SELECT = "Saved jobs"
NEW_JOB = "New job"
JOB_TITLE = "Job title"
JOB_TEXT = "Job description"
JOB_TEXT_HELP = "Type or paste the text. You can also change the text at any time."
JOB_UPLOAD = "Load the description from a file (PDF or TXT)"
JOB_SAVE = "Save job"
JOB_DELETE = "Delete job"
JOB_SAVED = "The job is saved."
JOB_DELETED = "The job is deleted."
JOB_NEED_TITLE = "Add a job title to save the job."
JOB_NEED_TEXT = "Add a job description first."
JOB_FILE_ERROR = "The app cannot read this file. Try a different file."

RESUME_UPLOAD = "Add resumes (PDF files)"
RESUME_HELP = "You can add many files at one time."
RESUME_COUNT = "{n} resume(s) added."

RUN = "Screen resumes"
NEED_RESUMES = "Add at least one resume first."
READING = "Reading {name}..."
ANALYZING = "Checking {name}..."
DONE = "Done."

USE_AI = "Use AI to read the resumes"
USE_AI_HELP = "AI finds skills that use different words. It uses a small number of tokens."
NO_KEY = "No API key found. The app uses local matching only. See the README to add a key."
AI_FAILED = "The AI did not answer for some files. The app used local matching for them."
FILE_NO_TEXT = "The app cannot read {name}. The PDF has no text. It can be a scan of an image."

SUMMARY = "{strong} of {total} resume(s) are a strong match."
JOB_NEEDS = "Skills the job needs"
MIN_YEARS = "Years of experience the job needs"

COL_RANK = "Rank"
COL_NAME = "Candidate"
COL_MATCH = "Match"
COL_RESULT = "Result"
VERDICT_STRONG = "Strong match"
VERDICT_POSSIBLE = "Possible match"
VERDICT_WEAK = "Weak match"

SKILLS_FOUND = "Skills found"
SKILLS_MISSING = "Skills not found"
NONE = "None"
YEARS = "Years of experience (estimate)"
AI_NOTE = "Note"
SCORE_PARTS = "How the score is made"
PART_SKILLS = "Skills"
PART_EXPERIENCE = "Experience"
PART_TEXT = "Text match"
PART_AI = "AI view"

DOWNLOAD = "Download results (CSV)"
SKIP_REASONS = {
    "short": "{name} has too little text. The app skipped it.",
    "long": "{name} is very long. It does not look like a resume. The app skipped it.",
    "same_as_job": "{name} has the same text as the job description. The app skipped it.",
    "job": "{name} looks like a job description. The app skipped it.",
    "other": "{name} does not look like a resume. The app skipped it.",
}
NO_VALID = "The app found no valid resumes. Add resume PDFs and try again."
