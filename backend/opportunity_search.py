import requests
import re


REMOTIVE_API_URL = "https://remotive.com/api/remote-jobs"


# =========================================================
# BASIC HELPERS
# =========================================================

def normalize(text):
    """
    Convert text to lowercase and remove extra spaces.
    """
    return " ".join(
        str(text).lower().strip().split()
    )


def clean_description(description):
    """
    Remove unrelated 'NOT YOUR TECH STACK' sections
    from job descriptions.

    These sections often contain many technologies that
    are NOT actually required for the current job.
    """

    description = str(description)

    markers = [
        "not your tech stack?",
        "not your tech stack",
        "we're placing senior developers",
        "we are placing senior developers",
        "we have a variety of projects"
    ]

    lower_description = description.lower()

    positions = []

    for marker in markers:

        position = lower_description.find(marker)

        if position != -1:
            positions.append(position)

    if positions:

        first_position = min(positions)

        description = description[:first_position]

    return normalize(description)


def job_text(job):
    """
    Combine the important parts of a job.
    """

    title = normalize(
        job.get("title", "")
    )

    category = normalize(
        job.get("category", "")
    )

    tags = job.get(
        "tags",
        []
    )

    if isinstance(tags, list):

        tags = " ".join(
            normalize(tag)
            for tag in tags
        )

    else:

        tags = normalize(tags)

    description = clean_description(
        job.get("description", "")
    )

    return normalize(
        f"{title} {category} {tags} {description}"
    )


# =========================================================
# LOCATION MATCHING
# =========================================================

def location_matches(job_location, user_location):
    """
    Check whether the job location matches
    the user's preferred location.
    """

    job_location = normalize(
        job_location
    )

    user_location = normalize(
        user_location
    )

    # Empty location
    if not user_location:
        return True

    # Worldwide / Remote
    if user_location in ("worldwide", "remote"):
        return True

    # Job is worldwide
    if "worldwide" in job_location:
        return True

    # Direct match
    if user_location in job_location:
        return True

    # Location aliases
    # These allow the frontend city/state selections to match
    # the location text returned by the Remotive API.
    location_aliases = {

        "india": ["india", "indian"],
        "hyderabad": ["hyderabad"],
        "visakhapatnam": ["visakhapatnam", "vizag"],
        "chennai": ["chennai", "madras"],
        "bengaluru": ["bengaluru", "bangalore"],
        "pune": ["pune"],
        "mumbai": ["mumbai", "bombay"],
        "delhi": ["delhi", "new delhi"],
        "delhi ncr": [
            "delhi ncr", "delhi", "new delhi", "gurugram",
            "gurgaon", "noida", "faridabad", "ghaziabad"
        ],
        "andhra pradesh": ["andhra pradesh", "visakhapatnam", "vizag", "vijayawada", "guntur"],
        "telangana": ["telangana", "hyderabad", "warangal"],
        "tamil nadu": ["tamil nadu", "chennai", "coimbatore", "madurai"],
        "karnataka": ["karnataka", "bengaluru", "bangalore", "mysuru", "mysore"],
        "maharashtra": ["maharashtra", "mumbai", "pune", "nagpur", "nashik"],
        "remote": ["remote", "worldwide", "anywhere", "work from home"],
        "worldwide": ["worldwide", "remote", "anywhere", "work from home"],
        "usa": ["usa", "united states", "u.s.", "us"],
        "uk": ["uk", "united kingdom", "u.k."],
        "canada": ["canada"],
        "australia": ["australia"],
        "singapore": ["singapore"]
    }

    aliases = location_aliases.get(
        user_location,
        [user_location]
    )

    for alias in aliases:

        if alias in job_location:
            return True

    return False


# =========================================================
# OPPORTUNITY TYPE MATCHING
# =========================================================

def opportunity_type_matches(
    job,
    opportunity_type
):

    opportunity_type = normalize(
        opportunity_type
    )

    # Any opportunity
    if (
        not opportunity_type
        or opportunity_type == "any opportunity"
    ):
        return True

    title = normalize(
        job.get("title", "")
    )

    description = clean_description(
        job.get("description", "")
    )

    category = normalize(
        job.get("category", "")
    )

    text = f"{title} {description} {category}"

    # =====================================================
    # INTERNSHIP
    # =====================================================

    if opportunity_type == "internship":

        internship_terms = [

            "internship",
            "intern position",
            "intern role",
            "intern opportunity",
            "summer intern",
            "winter intern",
            "student intern",
            "graduate intern",
            "engineering intern",
            "software intern",
            "machine learning intern",
            "ai intern",
            "data science intern",
            "data analyst intern",
            "python intern",
            "ml intern"
        ]

        if any(
            term in text
            for term in internship_terms
        ):
            return True

        words = text.split()

        if "intern" in words:
            return True

        return False

    # =====================================================
    # PART-TIME
    # =====================================================

    if opportunity_type == "part-time job":

        return (
            "part-time" in text
            or "part time" in text
            or "parttime" in text
        )

    # =====================================================
    # FULL-TIME
    # =====================================================

    if opportunity_type == "full-time job":

        # Explicit full-time
        if (
            "full-time" in text
            or "full time" in text
        ):
            return True

        # Explicit part-time
        if (
            "part-time" in text
            or "part time" in text
            or "parttime" in text
        ):
            return False

        # Internship
        if (
            "internship" in text
            or "intern position" in text
            or "intern role" in text
            or "intern opportunity" in text
            or " intern " in f" {text} "
        ):
            return False

        # If no type is specified,
        # allow the job.
        return True

    return True


# =========================================================
# SKILL TEXT MATCHING
# =========================================================

def skill_matches_text(skill, text):
    """
    Match a user skill safely.

    This works with arbitrary skills entered by the user.
    No predefined skill list is required.
    """

    skill = normalize(skill)
    text = normalize(text)

    if not skill:
        return False

    # Exact phrase
    if skill in text:
        return True

    # Handle punctuation such as:
    # C++, C#, .NET, Node.js, etc.
    escaped_skill = re.escape(skill)

    pattern = rf"(?<!\w){escaped_skill}(?!\w)"

    return bool(
        re.search(
            pattern,
            text,
            re.IGNORECASE
        )
    )


# =========================================================
# RELEVANCE SCORING
# =========================================================

def calculate_relevance(
    job,
    skills
):
    """
    Calculate relevance ONLY from the user's skills.

    Important:
    - Title = strongest match
    - Tags = strong match
    - Category = moderate match
    - Main description = weaker match
    - Unrelated 'NOT YOUR TECH STACK' sections
      are removed
    """

    title = normalize(
        job.get("title", "")
    )

    category = normalize(
        job.get("category", "")
    )

    tags = job.get(
        "tags",
        []
    )

    if isinstance(tags, list):

        tags_text = " ".join(
            normalize(tag)
            for tag in tags
        )

    else:

        tags_text = normalize(tags)

    description = clean_description(
        job.get("description", "")
    )

    score = 0

    matched_skills = []

    for skill in skills:

        skill = normalize(skill)

        if not skill:
            continue

        # =================================================
        # TITLE MATCH
        # =================================================

        if skill_matches_text(
            skill,
            title
        ):

            score += 30
            matched_skills.append(skill)

            continue

        # =================================================
        # TAG MATCH
        # =================================================

        if skill_matches_text(
            skill,
            tags_text
        ):

            score += 20
            matched_skills.append(skill)

            continue

        # =================================================
        # CATEGORY MATCH
        # =================================================

        if skill_matches_text(
            skill,
            category
        ):

            score += 12
            matched_skills.append(skill)

            continue

        # =================================================
        # DESCRIPTION MATCH
        # =================================================

        if skill_matches_text(
            skill,
            description
        ):

            score += 5
            matched_skills.append(skill)

    # Remove duplicate skills
    matched_skills = list(
        dict.fromkeys(
            matched_skills
        )
    )

    return score, matched_skills


# =========================================================
# SEARCH OPPORTUNITIES
# =========================================================

def search_opportunities(
    skills,
    location,
    opportunity_type="Any Opportunity"
):

    print("\n====================================")
    print("       Searching Opportunities")
    print("====================================")

    print("Skills:", skills)
    print("Location:", location)
    print("Opportunity Type:", opportunity_type)

    # =====================================================
    # GET REAL JOBS
    # =====================================================

    try:

        response = requests.get(
            REMOTIVE_API_URL,
            timeout=15
        )

        print(
            "Remotive Status:",
            response.status_code
        )

        response.raise_for_status()

        data = response.json()

    except Exception as e:

        print(
            "Error fetching opportunities:",
            e
        )

        return []

    jobs = data.get(
        "jobs",
        []
    )

    print(
        "Total jobs received:",
        len(jobs)
    )

    # =====================================================
    # FILTER RESULTS
    # =====================================================

    location_count = 0
    type_count = 0
    relevance_count = 0

    relevant_jobs = []

    for job in jobs:

        # -------------------------------------------------
        # LOCATION
        # -------------------------------------------------

        job_location = job.get(
            "candidate_required_location",
            ""
        )

        if not location_matches(
            job_location,
            location
        ):
            continue

        location_count += 1

        # -------------------------------------------------
        # OPPORTUNITY TYPE
        # -------------------------------------------------

        if not opportunity_type_matches(
            job,
            opportunity_type
        ):
            continue

        type_count += 1

        # -------------------------------------------------
        # SKILL RELEVANCE
        # -------------------------------------------------

        score, matched_skills = calculate_relevance(
            job,
            skills
        )

        # No skill match
        if score <= 0:
            continue

        relevance_count += 1

        # -------------------------------------------------
        # ADD RESULT
        # -------------------------------------------------

        relevant_jobs.append(
            {
                "title": job.get(
                    "title",
                    ""
                ),

                "company": job.get(
                    "company_name",
                    ""
                ),

                "location": job.get(
                    "candidate_required_location",
                    ""
                ),

                "category": job.get(
                    "category",
                    ""
                ),

                "url": job.get(
                    "url",
                    ""
                ),

                "tags": job.get(
                    "tags",
                    []
                ),

                "matched_skills": matched_skills,

                "relevance_score": score,

                "description": job.get(
                    "description",
                    ""
                )
            }
        )

    # =====================================================
    # DEBUG INFORMATION
    # =====================================================

    print("\n========== FILTER RESULTS ==========")

    print(
        "After location filter:",
        location_count
    )

    print(
        "After opportunity type filter:",
        type_count
    )

    print(
        "After skill relevance filter:",
        relevance_count
    )

    # =====================================================
    # SORT
    # =====================================================

    relevant_jobs.sort(
        key=lambda x: x["relevance_score"],
        reverse=True
    )

    # =====================================================
    # TOP 5
    # =====================================================

    results = relevant_jobs[:5]

    print(
        "\nFound",
        len(results),
        "relevant opportunities"
    )

    # =====================================================
    # PRINT RESULTS
    # =====================================================

    for job in results:

        print("\n----------------------------")

        print(
            "Title:",
            job["title"]
        )

        print(
            "Company:",
            job["company"]
        )

        print(
            "Location:",
            job["location"]
        )

        print(
            "Matched Skills:",
            job["matched_skills"]
        )

        print(
            "Relevance Score:",
            job["relevance_score"]
        )

        print(
            "URL:",
            job["url"]
        )

    return results


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    opportunities = search_opportunities(

        skills=[
            "Python",
            "TensorFlow"
        ],

        location="Worldwide",

        opportunity_type="Internship"
    )

    for job in opportunities:

        print("\n============================")

        print(
            "Title:",
            job["title"]
        )

        print(
            "Company:",
            job["company"]
        )

        print(
            "Matched Skills:",
            job["matched_skills"]
        )

        print(
            "Score:",
            job["relevance_score"]
        )

        print(
            "URL:",
            job["url"]
        )