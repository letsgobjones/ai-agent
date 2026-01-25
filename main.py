import os
from dotenv import load_dotenv
from google import genai
import argparse


def main():
    # 1. Configuration/Setup
    load_dotenv()

    # 2. Retrieve and Validate API Key
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError(
            "GEMINI_API_KEY not found. Please ensure it is set in your .env file"
        )
    print("API Key successfully loaded!")

    # 3. Initialize the Client
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()
    # Now we can acess 'args.user_prompt'

    # 4. Generate Content
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=args.user_prompt,
    )

    # 5. Output the result
    if not response.usage_metadata:
        raise RuntimeError("Usage metadate not avilable.")

    print(f"User prompt: {args.user_prompt}")
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    print(f"Total tokens: {response.usage_metadata.total_token_count}")
    print("Response")
    print(response.text)


if __name__ == "__main__":
    main()
