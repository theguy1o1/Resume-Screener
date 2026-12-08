"""Skill list and local skill matching. No API calls here."""
import re

# Words that mean the same skill.
ALIASES = {
    "javascript": ["js", "ecmascript"],
    "typescript": ["ts"],
    "machine learning": ["ml"],
    "natural language processing": ["nlp"],
    "artificial intelligence": ["ai"],
    "deep learning": ["dl"],
    "postgresql": ["postgres"],
    "mongodb": ["mongo"],
    "kubernetes": ["k8s"],
    "amazon web services": ["aws"],
    "google cloud": ["gcp", "google cloud platform"],
    "node.js": ["nodejs", "node js", "node"],
    "react": ["reactjs", "react.js"],
    "vue": ["vuejs", "vue.js"],
    "c++": ["cpp"],
    "c#": ["csharp"],
    "ci/cd": ["cicd", "continuous integration"],
    "rest api": ["restful", "rest apis", "restful api"],
    "scikit-learn": ["sklearn"],
    "power bi": ["powerbi"],
    "project management": ["project manager"],
}

# A starter list. The app uses it when the AI is off.
VOCAB = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "php",
    "ruby", "swift", "kotlin", "sql", "r", "matlab", "bash",
    "html", "css", "react", "angular", "vue", "node.js", "django", "flask",
    "fastapi", "spring", "express", ".net", "flutter",
    "machine learning", "deep learning", "natural language processing",
    "computer vision", "data analysis", "data science", "statistics",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
    "tableau", "power bi", "excel", "spark", "hadoop", "airflow",
    "mysql", "postgresql", "mongodb", "redis", "sqlite", "elasticsearch",
    "git", "github", "docker", "kubernetes", "linux", "ci/cd", "jenkins",
    "terraform", "amazon web services", "azure", "google cloud",
    "rest api", "graphql", "microservices", "api",
    "arduino", "iot", "embedded systems", "raspberry pi",
    "agile", "scrum", "jira", "project management", "communication",
    "leadership", "teamwork", "problem solving", "testing", "unit testing",
    "selenium", "cybersecurity", "networking", "figma", "ui design", "seo",
    "accounting", "sales", "customer service", "recruitment",
]


def _pattern(term: str) -> re.Pattern:
    # The lookarounds keep "c" out of "react" and "java" out of "javascript".
    return re.compile(r"(?<![\w+#.])" + re.escape(term.lower()) + r"(?![\w+#])")


def has_skill(skill: str, text_lower: str) -> bool:
    """Return True if the text has the skill or one of its aliases."""
    skill = skill.lower().strip()
    terms = [skill] + ALIASES.get(skill, [])
    # Also accept the reverse: the skill is an alias of a main term.
    for main, alts in ALIASES.items():
        if skill in alts:
            terms.append(main)
            terms.extend(alts)
    return any(_pattern(t).search(text_lower) for t in set(terms))


def find_skills_in_text(text: str) -> list:
    """Find known skills in a text. Used for a job description when AI is off."""
    low = text.lower()
    return [s for s in VOCAB if has_skill(s, low)]
