from core import extract_search_query
from ledger import find_notes

questions = [
    "What did I purchase yesterday?",
    "Do I have watermelon with me currently?",
    "What did I buy yesterday?"
]

for question in questions:

    print("\nUSER QUESTION:", question)

    query = extract_search_query(question)

    print("SEARCH QUERY:", query)

    results = find_notes(query, limit=5)

    print("\nMATCHING NOTES:")

    if results:
        for note in results:
            print("Text:", note["text"])
            print("Distance:", round(note["distance"], 4))
    else:
        print("No matching notes found.")

    print("-" * 50)