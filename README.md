# PolicyGuard — AI Answer Grounding Checker

**A lightweight, deterministic Python tool for verifying AI-generated answers against reference policy documents.**

PolicyGuard evaluates AI-generated responses claim by claim and determines whether each statement is supported by a reference document. It identifies unsupported claims, partial matches, numerical contradictions, and potentially omitted policy facts.

Built using Python and Scikit-learn, it requires no paid API or external AI service.

## Key Features

- **Claim-level verification:** Breaks AI answers into individual statements and evaluates them independently.
- **Evidence matching:** Identifies the closest matching sentence from the reference document.
- **Four verification verdicts:**
  - `SUPPORTED` — The claim has sufficient matching evidence.
  - `PARTIALLY_SUPPORTED` — The claim overlaps with the reference but may contain incomplete information.
  - `NOT_SUPPORTED` — No sufficient supporting evidence was found.
  - `CONTRADICTED` — A numerical conflict was detected against the closest matching reference statement.
- **Missing-fact detection:** Identifies potentially omitted policy statements.
- **Similarity scoring:** Uses TF-IDF and cosine similarity to compare claims against reference sentences.
- **Command-line interface:** Run checks with a single command.
- **Automated testing:** Includes pytest tests covering core verification scenarios.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Core implementation |
| Scikit-learn | Text vectorization and similarity |
| TF-IDF | Text feature extraction |
| Cosine Similarity | Evidence matching |
| Regular Expressions | Sentence extraction and numerical parsing |
| Pytest | Automated testing |

## Project Structure

```text
aianschecker/
│
├── checker/
│   ├── __init__.py
│   ├── analyzer.py
│   └── cli.py
│
├── examples/
│   ├── reference.txt
│   └── answers.json
│
├── tests/
│   └── test_analyzer.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/satyaa133/aianschecker.git
cd aianschecker
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

Activate it:

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

PolicyGuard accepts two inputs:

1. A reference policy document in plain text format.
2. An AI-generated answer that needs verification.

Run the checker:

```bash
python -m checker.cli \
--reference examples/reference.txt \
--answer "Customers can request a refund within 30 days of purchase."
```

### Example Reference Policy

```text
Refund Policy

1. Customers can request a refund within 30 days of purchase.
2. Refunds are processed within 5 to 7 business days after approval.
3. Digital products are non-refundable.
4. Customers must provide their original purchase receipt when requesting a refund.
5. Refund requests must be submitted through the official customer support portal.
```

### Example Verification Scenarios

| AI-generated claim | Expected verdict |
|---|---|
| Customers can request a refund within 30 days of purchase. | SUPPORTED |
| Customers can request a refund within 90 days of purchase. | CONTRADICTED |
| Refunds are processed within 5 business days after approval. | PARTIALLY_SUPPORTED |
| Customers receive free shipping on every order. | NOT_SUPPORTED |

### Sample Output

```text
======================================================================
                 POLICYGUARD
           AI ANSWER VERIFICATION REPORT
======================================================================

CLAIM 1
Statement  : Customers can request a refund within 30 days of purchase.
Verdict    : SUPPORTED
Similarity : 100.00%
Evidence   : Customers can request a refund within 30 days of purchase.

----------------------------------------------------------------------

FINAL SUMMARY
Total claims          : 1
Supported             : 1
Partially supported   : 0
Not supported         : 0
Contradicted          : 0

POTENTIALLY MISSING POLICY FACTS
1. Refunds are processed within 5 to 7 business days after approval.
2. Digital products are non-refundable.
3. Customers must provide their original purchase receipt when requesting a refund.
4. Refund requests must be submitted through the official customer support portal.

======================================================================
```

Similarity scores are illustrative and depend on the input text.

## How It Works

PolicyGuard follows a simple verification pipeline.

**1. Document preprocessing**

The reference document is cleaned to remove headings, numbering, and list markers before sentence extraction.

**2. Claim extraction**

The AI-generated answer is divided into individual sentences. Each sentence is treated as a separate claim.

**3. TF-IDF vectorization**

The reference sentences and individual claims are transformed into numerical feature vectors using TF-IDF.

**4. Evidence matching**

Cosine similarity calculates the similarity between each claim and the reference sentences. The highest-scoring sentence is selected as the closest evidence.

**5. Verdict classification**

A rule-based layer uses similarity thresholds and numerical comparisons to assign one of four verdicts.

**6. Missing-fact detection**

Each reference sentence is compared against the AI answer. Statements with insufficient similarity are reported as potentially missing policy facts.

**7. Report generation**

The CLI displays individual verdicts, matching evidence, similarity scores, summary counts, and potential omissions.

## Running Tests

Run the complete test suite from the project root:

```bash
python -m pytest -v
```

### Test Coverage

The current test suite contains seven tests:

| Test | Purpose |
|---|---|
| Supported claim | Checks correctly grounded statements |
| Unsupported claim | Checks statements without matching evidence |
| Partially supported claim | Checks incomplete numerical information |
| Multiple claims | Checks multiple statements in one answer |
| Empty reference | Validates empty-input handling |
| Contradicted claim | Checks conflicting numerical facts |
| Missing-fact detection | Checks identification of omitted policy statements |

## Design Decisions

I chose TF-IDF and cosine similarity instead of relying on a paid LLM API.

The main reasons were:

- Deterministic and reproducible results.
- No API keys or external services required.
- Low computational overhead.
- Straightforward implementation and testing.
- Easy inspection of matching evidence and similarity scores.

The verification logic is separated from the CLI, making the core analyzer reusable in other applications.

## Limitations and Known Failure Cases

PolicyGuard is a lightweight baseline, not a complete natural-language reasoning system.

1. **Lexical similarity vs. factual support:** TF-IDF measures word overlap and does not establish semantic entailment.
2. **Numerical reasoning:** Contradiction detection currently focuses on numerical differences and can misinterpret unrelated numbers or multiple numerical conditions.
3. **Contextual contradictions:** General logical contradictions, negation, and complex policy conditions are not comprehensively detected.
4. **Missing-fact detection:** The tool may flag policy statements that are not necessary for a particular response.
5. **Sentence extraction:** Basic sentence splitting may not handle every document structure or abbreviation correctly.

A high similarity score should not be interpreted as proof that a claim is factually correct.

## Future Improvements

- Integrate a Natural Language Inference (NLI) model for stronger entailment and contradiction detection.
- Improve numerical, date, and conditional reasoning.
- Support PDF and DOCX reference documents.
- Improve evidence ranking across multiple reference sentences.
- Add a web interface for non-technical users.
- Introduce configurable verification thresholds.
- Expand testing with paraphrases and more complex policy examples.

## Final Note

PolicyGuard demonstrates a simple, transparent approach to checking whether AI-generated responses are grounded in a reference document.

The implementation prioritizes reproducibility, explainability, and testability while documenting the limitations of similarity-based verification.

**No paid API, external AI service, or API key is required.**

---

**Repository:** https://github.com/satyaa133/aianschecker
