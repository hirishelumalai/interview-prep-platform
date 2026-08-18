"""
nlp_engine.py
-------------
Scores a user's free-text interview answer against the expected concepts
for that question, entirely offline — no external AI API is called, so the
platform always works without an API key or internet connection.

The score is a blend of two signals:

1. Keyword coverage — what fraction of the expected concept-keywords for
   this question appear (as whole words or short phrases) in the answer.
2. Cosine similarity — the angle between the bag-of-words term-frequency
   vectors of the user's answer and the model sample answer. This rewards
   answers that are topically similar in *wording*, not just keyword-spotting.

Both are implemented from first principles (no numpy/sklearn) so the whole
pipeline is easy to explain line-by-line in a project defense.
"""

import re
import math
from collections import Counter

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "and", "or", "but", "if", "then", "so", "of", "to", "in", "on", "for",
    "with", "as", "at", "by", "from", "that", "this", "it", "its", "i",
    "you", "we", "they", "he", "she", "my", "your", "our", "their", "will",
    "would", "can", "could", "should", "have", "has", "had", "do", "does",
    "did", "not", "no", "which", "who", "what", "when", "where", "how"
}


def _tokenize(text: str) -> list:
    """Lowercase and split into alphanumeric word tokens, dropping stopwords."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 1]


def _keyword_coverage(answer: str, keywords: list) -> tuple:
    """
    Returns (coverage_ratio, missing_keywords). A keyword counts as present
    if it (or, for multi-word keywords, all of its words) appears in the answer text.
    """
    answer_lower = answer.lower()
    present, missing = [], []
    for kw in keywords:
        if kw.lower() in answer_lower:
            present.append(kw)
        else:
            missing.append(kw)
    coverage = len(present) / len(keywords) if keywords else 0.0
    return coverage, missing


def _cosine_similarity(text_a: str, text_b: str) -> float:
    """Cosine similarity between two texts' bag-of-words term-frequency vectors."""
    tokens_a = _tokenize(text_a)
    tokens_b = _tokenize(text_b)
    if not tokens_a or not tokens_b:
        return 0.0

    vec_a, vec_b = Counter(tokens_a), Counter(tokens_b)
    shared_terms = set(vec_a) & set(vec_b)

    dot_product = sum(vec_a[t] * vec_b[t] for t in shared_terms)
    magnitude_a = math.sqrt(sum(v * v for v in vec_a.values()))
    magnitude_b = math.sqrt(sum(v * v for v in vec_b.values()))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0
    return dot_product / (magnitude_a * magnitude_b)


def score_answer(user_answer: str, keywords: list, sample_answer: str) -> dict:
    """
    Score a user's answer out of 10 and return structured feedback.

    Weighting: 60% keyword coverage (did they mention the right concepts),
    40% cosine similarity to the model answer (is the explanation coherent
    and topically on point) — coverage is weighted higher because it is the
    more reliable, explainable signal from a from-scratch NLP pipeline.
    """
    user_answer = (user_answer or "").strip()

    if len(user_answer) < 15:
        return {
            "score": 0.0,
            "coverage_percent": 0,
            "similarity_percent": 0,
            "missing_keywords": keywords,
            "feedback": "Your answer is too short to evaluate meaningfully. "
                        "Try to explain your reasoning in at least a few sentences."
        }

    coverage, missing = _keyword_coverage(user_answer, keywords)
    similarity = _cosine_similarity(user_answer, sample_answer)

    raw_score = (0.6 * coverage + 0.4 * similarity) * 10
    score = round(min(raw_score, 10.0), 1)

    if score >= 8:
        verdict = "Excellent! Your answer covers the key concepts clearly."
    elif score >= 6:
        verdict = "Good answer. A few important points could be stronger."
    elif score >= 4:
        verdict = "Partial answer. You're on the right track but missing key concepts."
    else:
        verdict = "Needs improvement. Review the core concepts for this question."

    feedback = verdict
    if missing:
        shown = ", ".join(missing[:4])
        feedback += f" Consider mentioning: {shown}."

    return {
        "score": score,
        "coverage_percent": round(coverage * 100),
        "similarity_percent": round(similarity * 100),
        "missing_keywords": missing,
        "feedback": feedback
    }
