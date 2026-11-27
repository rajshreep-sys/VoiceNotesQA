from ledger import find_notes

results = find_notes("Elephant", limit=5)

print("\nSEARCH RESULTS WITH IDs:")

for note in results:
    print("ID:", note["id"])
    print("TEXT:", note["text"])
    print("DISTANCE:", note["distance"])
    print("-" * 40)