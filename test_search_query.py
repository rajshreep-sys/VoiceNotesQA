from core import extract_search_query

test_questions = [
    "What is my Python assignment deadline?",
    "What did I purchase yesterday?",
    "Did I buy watermelon yesterday?",
    "What did I save about Rahul?",
    "When is my project presentation?",
    "What did I buy last Sunday?"
]

for question in test_questions:

    print("\n" + "=" * 60)
    print("QUESTION:", question)

    query = extract_search_query(question)

    print("SEARCH QUERY:", query)

print("\nALL TESTS COMPLETED")