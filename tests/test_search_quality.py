from ledger import find_notes

test_queries = [
    "watermelon",
    "purchased watermelon yesterday",
    "what did I buy yesterday",
    "Python assignment deadline",
    "Rahul project meeting",
    "elephant"
]

for query in test_queries:

    print("\n" + "=" * 65)
    print("QUERY:", query)

    results = find_notes(query, limit=5)

    for index, note in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Text:", note["text"])
        print("Semantic distance:", note["distance"])
        print("Hybrid relevance:", round(
            note.get("relevance_score", 0), 4
        ))
        print("ID:", note["id"])

print("\nALL RETRIEVAL TESTS COMPLETED")