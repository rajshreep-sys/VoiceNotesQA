from ledger import find_notes
from core import answer_question

question = "What is my Python assignment deadline?"

print("\nQUESTION:", question)

# Step 1: Retrieve matching notes
notes = find_notes(question, limit=5)

print("\nRETRIEVED NOTES:")
for note in notes:
    print("-", note["text"])

# Step 2: Generate the answer using retrieved notes
print("\nGENERATED ANSWER:")

answer = answer_question(question, notes)

print(answer)