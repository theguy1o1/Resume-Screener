# Resume Screener

This app compares resumes with a job description. It ranks the candidates and shows the skills each person has.

## What it does
1. Compare a job description with each resume.
2. Compare skills and years of experience.
3. Show a match percentage and the skills that match.
4. Upload, edit, save and delete job descriptions.
5. Read many PDF resumes at one time.

## Set up
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
```
Open `.env` and add your free key from https://console.groq.com/keys.

**Never put the key in the code. Never upload `.env` to GitHub.** The `.gitignore` file blocks it.

## Run
```bash
streamlit run app.py
```

## How the score is made
| Part | Weight with AI | Weight without AI |
|------|---------------|-------------------|
| Skills found | 50% | 60% |
| Years of experience | 20% | 20% |
| Text match (TF-IDF) | 10% | 20% |
| AI view | 20% | 0% |

A score of 70 or more is a strong match. A score of 50 to 69 is a possible match.
Change the weights and limits in `screener/config.py`.

## How the app saves tokens
- The app extracts text and checks skills on your computer first. This costs no tokens.
- The AI reads each job description one time.
- The AI gets only the first 3,500 characters of a resume.
- The AI gets a short list of skills, not the full job description.
- The AI must reply with short JSON. The reply limit is 200 tokens.
- The app saves each AI answer in `.cache/`. The same file never costs tokens two times.
- The app waits between calls to stay inside free rate limits.

For N resumes, the app makes about N + 1 calls. Each call uses about 1,200 tokens.

## Files
```
app.py                  The user interface
screener/text.py        All words on the screen
screener/config.py      Settings and limits
screener/pdf_reader.py  PDF to text
screener/skills.py      Skill list and matching
screener/experience.py  Years of experience
screener/similarity.py  TF-IDF text match
screener/ai_client.py   Groq calls and cache
screener/pipeline.py    Main steps and score
screener/jobs.py        Saved job descriptions
```

## Limits
- The app cannot read scanned PDFs. They have no text.
- The years of experience are an estimate.
- Use the app as a help for people. Do not use it as the only way to decide.
