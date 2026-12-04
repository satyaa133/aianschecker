import argparse
import sys
from pathlib import Path

from checker.analyzer import analyze_answer, find_missing_facts


def main():
    parser = argparse.ArgumentParser(
        description="PolicyGuard - AI Answer Grounding Checker"
    )

    parser.add_argument(
        "--reference",
        required=True,
        help="Path to the reference policy text file"
    )

    parser.add_argument(
        "--answer",
        required=True,
        help="AI-generated answer to verify"
    )

    args = parser.parse_args()

    reference_path = Path(args.reference)

    if not reference_path.is_file():
        parser.error(f"Reference file not found: {reference_path}")

    try:
        reference_text = reference_path.read_text(encoding="utf-8")

        results = analyze_answer(reference_text, args.answer)
        missing_facts = find_missing_facts(
            reference_text,
            args.answer
        )

    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    counts = {
        "SUPPORTED": 0,
        "PARTIALLY_SUPPORTED": 0,
        "NOT_SUPPORTED": 0,
        "CONTRADICTED": 0
    }

    print("\n" + "=" * 70)
    print("                 POLICYGUARD")
    print("           AI ANSWER VERIFICATION REPORT")
    print("=" * 70)

    for index, result in enumerate(results, start=1):

        verdict = result["verdict"]
        counts[verdict] += 1

        print(f"\nCLAIM {index}")
        print(f"Statement  : {result['claim']}")
        print(f"Verdict    : {verdict}")
        print(f"Similarity : {result['similarity']:.2%}")
        print(f"Evidence   : {result['evidence'] or 'No matching evidence'}")
        print("-" * 70)

    print("\nFINAL SUMMARY")
    print(f"Total claims          : {len(results)}")
    print(f"Supported             : {counts['SUPPORTED']}")
    print(f"Partially supported   : {counts['PARTIALLY_SUPPORTED']}")
    print(f"Not supported         : {counts['NOT_SUPPORTED']}")
    print(f"Contradicted          : {counts['CONTRADICTED']}")

    print("\nPOTENTIALLY MISSING POLICY FACTS")

    if missing_facts:
        for index, item in enumerate(missing_facts, start=1):
            print(f"{index}. {item['fact']}")
            print(f"   Similarity: {item['similarity']:.2%}")
    else:
        print("No potential omissions detected.")

    print("=" * 70)


if __name__ == "__main__":
    main()
