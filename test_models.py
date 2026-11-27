
from google import genai
from google.genai import types
from config import GEMINI_API_KEY

# Initialize Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(
        timeout=30000,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
)

# Models to test
models = [
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite"
]

# Test each model
for model in models:

    print("\n" + "=" * 45)
    print("Testing:", model)

    try:
        response = client.models.generate_content(
            model=model,
            contents="Reply with exactly: SUCCESS",
            config=types.GenerateContentConfig(
                max_output_tokens=20
            )
        )

        print("STATUS: SUCCESS")
        print("RESPONSE:", response.text)

    except Exception as error:

        print("STATUS: FAILED")
        print("ERROR:", type(error).__name__)
        print("DETAILS:", error)

print("\nMODEL TESTING COMPLETED")
