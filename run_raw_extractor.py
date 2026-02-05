"""Run just the Raw Extractor agent against YC Graveyard data."""
import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents.data_integrity import RawExtractor
from src.state import SourceDocument

def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else "data/yc_graveyard_input.json"

    with open(input_file, "r") as f:
        docs_data = json.load(f)

    source_documents = [SourceDocument(**doc) for doc in docs_data]

    state = {
        "source_documents": source_documents,
        "extracted_facts": [],
    }

    print(f"Running Raw Extractor on {len(source_documents)} document(s)...")
    extractor = RawExtractor()
    result = extractor.invoke(state)

    facts = result["extracted_facts"]
    print(f"\nExtracted {len(facts)} facts.\n")

    # Save output
    output = [{"fact": f.fact, "source_ref": f.source_ref, "timestamp": f.timestamp} for f in facts]
    output_file = "data/yc_graveyard_extracted.json"
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"Results saved to {output_file}")

    # Print first 10 facts as preview
    for i, fact in enumerate(facts[:10]):
        print(f"\n[{i+1}] {fact.fact}")
        print(f"    Source: {fact.source_ref} | Time: {fact.timestamp}")

    if len(facts) > 10:
        print(f"\n... and {len(facts) - 10} more facts (see {output_file})")

if __name__ == "__main__":
    main()
