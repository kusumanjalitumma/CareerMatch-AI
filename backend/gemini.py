import os
from google import genai
from groq import Groq


# ---------------- GEMINI ----------------

gemini_client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# ---------------- GROQ ----------------

groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_response(prompt):

    # Try Gemini first
    try:
        response = gemini_client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt
        )

        return response.output_text

    except Exception as e:

        print("Gemini failed. Switching to Groq...")
        print("Gemini error:", e)

    # If Gemini fails, use Groq
    try:
        response = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:

        print("Groq also failed.")
        print("Groq error:", e)

        return "AI analysis is temporarily unavailable."
if __name__ == "__main__":
    result = generate_response(
        "Explain Generative AI in 2 simple sentences."
    )

    print(result)