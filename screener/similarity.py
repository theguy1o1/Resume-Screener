"""Compare job text and resume text with TF-IDF. This runs on the computer. It costs no tokens."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def similarity_scores(jd_text: str, resume_texts: list) -> list:
    """Return a number from 0 to 1 for each resume."""
    if not resume_texts:
        return []
    try:
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        matrix = vec.fit_transform([jd_text] + resume_texts)
    except ValueError:  # empty text
        return [0.0] * len(resume_texts)
    raw = cosine_similarity(matrix[0:1], matrix[1:])[0]
    # Raw scores are low for real text. Scale them so 0.4 means a full match.
    return [float(min(1.0, r * 2.5)) for r in raw]
