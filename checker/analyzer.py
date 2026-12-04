import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Verdict constants
SUPPORTED = "SUPPORTED"
PARTIALLY_SUPPORTED = "PARTIALLY_SUPPORTED"
NOT_SUPPORTED = "NOT_SUPPORTED"
CONTRADICTED = "CONTRADICTED"



def split_sentences(text):
    """Clean document formatting and split text into sentences."""

    cleaned_lines = []

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        # Remove Markdown heading markers
        line = re.sub(r"^#{1,6}\s*", "", line)

        # Remove numbered and bullet list markers
        line = re.sub(r"^\s*(?:\d+[.)]\s*|[-*•]\s*)", "", line)

        # Ignore short title-case headings without sentence punctuation
        if (
            not re.search(r"[.!?]$", line)
            and len(line.split()) <= 5
            and all(word[0].isupper() for word in line.split())
        ):
            continue

        cleaned_lines.append(line)

    cleaned_text = " ".join(cleaned_lines)

    sentences = re.split(r"(?<=[.!?])\s+", cleaned_text)

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]



def extract_numbers(text):
    """Extract numerical values from text."""
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def compare_similarity(claim, evidence):
    """Calculate TF-IDF cosine similarity between two sentences."""
    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform([claim, evidence])

    return float(
        cosine_similarity(vectors[0], vectors[1])[0][0]
    )


def verify_claim(claim, reference_sentences):
    """Verify one claim against all reference sentences."""

    best_evidence = None
    best_score = 0.0

    for sentence in reference_sentences:
        score = compare_similarity(claim, sentence)

        if score > best_score:
            best_score = score
            best_evidence = sentence

    # No matching evidence
    if best_evidence is None:
        return {
            "claim": claim,
            "verdict": NOT_SUPPORTED,
            "similarity": 0.0,
            "evidence": None
        }

    claim_numbers = extract_numbers(claim)
    evidence_numbers = extract_numbers(best_evidence)

    # Numerical fact comparison
    if claim_numbers and evidence_numbers:

        if claim_numbers.isdisjoint(evidence_numbers):
            verdict = (
                CONTRADICTED
                if best_score >= 0.20
                else NOT_SUPPORTED
            )

        elif claim_numbers != evidence_numbers:
            verdict = PARTIALLY_SUPPORTED

        elif best_score >= 0.35:
            verdict = SUPPORTED

        else:
            verdict = NOT_SUPPORTED

    # Text similarity comparison
    elif best_score >= 0.45:
        verdict = SUPPORTED

    elif best_score >= 0.20:
        verdict = PARTIALLY_SUPPORTED

    else:
        verdict = NOT_SUPPORTED

    return {
        "claim": claim,
        "verdict": verdict,
        "similarity": round(best_score, 4),
        "evidence": best_evidence
    }


def analyze_answer(reference_text, answer_text):
    """
    Analyze an AI-generated answer claim by claim.

    Args:
        reference_text (str): Original policy document.
        answer_text (str): AI-generated response.

    Returns:
        list: Claim verdicts, similarity scores and supporting evidence.

    Raises:
        ValueError: If either input is empty.
    """

    if not reference_text.strip():
        raise ValueError("Reference document cannot be empty.")

    if not answer_text.strip():
        raise ValueError("AI answer cannot be empty.")

    reference_sentences = split_sentences(reference_text)
    answer_claims = split_sentences(answer_text)

    results = []

    for claim in answer_claims:
        result = verify_claim(claim, reference_sentences)
        results.append(result)

    return results


def find_missing_facts(reference_text, answer_text, threshold=0.20):
    """
    Identify reference sentences that may be missing
    from the AI-generated answer.

    Returns a list of potentially omitted policy facts.
    """

    reference_sentences = split_sentences(reference_text)
    answer_claims = split_sentences(answer_text)

    missing_facts = []

    for fact in reference_sentences:
        best_score = 0.0

        for claim in answer_claims:
            score = compare_similarity(fact, claim)
            best_score = max(best_score, score)

        if best_score < threshold:
            missing_facts.append({
                "fact": fact,
                "similarity": round(best_score, 4)
            })

    return missing_facts
