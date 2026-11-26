from gemini import generate_response


def analyze_opportunity(profile, job):

    prompt = f"""
You are an AI career matching assistant.

Analyze the following candidate and REAL job opportunity.

CANDIDATE:
Opportunity Type: {profile["opportunityType"]}
Domain: {profile["domain"]}
Skills: {", ".join(profile["skills"])}
Location: {profile["location"]}

REAL JOB OPPORTUNITY:
Title: {job["title"]}
Company: {job["company"]}
Location: {job["location"]}
Category: {job["category"]}
Description: {job["description"]}

Provide:

1. Match level: High, Medium, or Low
2. Matching skills
3. Missing or weak skills
4. Why this opportunity matches the candidate
5. What the candidate should improve before applying

IMPORTANT:
- Use ONLY the information provided above.
- Do NOT invent job details.
- Do NOT invent skills.
- Do NOT invent an application URL.
"""

    return generate_response(prompt)
if __name__ == "__main__":

    profile = {
        "opportunityType": "Internship",
        "domain": "Machine Learning",
        "skills": ["Python", "Pandas", "NumPy"],
        "location": "Worldwide"
    }

    job = {
        "title": "AI Response Evaluator",
        "company": "iMerit Technology",
        "location": "Worldwide",
        "category": "Artificial Intelligence",
        "description": "Evaluate AI-generated responses and perform research-related tasks.",
        "url": "https://example.com"
    }

    result = analyze_opportunity(profile, job)

    print("\n===== GEMINI ANALYSIS =====\n")
    print(result)