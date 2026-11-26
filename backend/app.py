from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from opportunity_search import search_opportunities
from ai_matcher import analyze_opportunity


app = FastAPI()


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# =========================================================
# USER PROFILE
# =========================================================

class Profile(BaseModel):

    opportunityType: str

    skills: list[str]

    location: str


# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():

    return {
        "message":
        "CareerMatch AI backend is running!"
    }


# =========================================================
# MATCH OPPORTUNITIES
# =========================================================

@app.post("/match")
def match_opportunities(
    profile: Profile
):

    # Convert Pydantic model
    # into dictionary

    user_profile = profile.model_dump()

    print("\n====================================")
    print("       CareerMatch AI Search")
    print("====================================")

    print(
        "Skills:",
        user_profile["skills"]
    )

    print(
        "Location:",
        user_profile["location"]
    )

    print(
        "Opportunity Type:",
        user_profile["opportunityType"]
    )

    # =====================================================
    # SEARCH REAL OPPORTUNITIES
    # =====================================================

    opportunities = search_opportunities(

        skills=user_profile["skills"],

        location=user_profile["location"],

        opportunity_type=
        user_profile["opportunityType"]
    )

    # =====================================================
    # SAFETY CHECK
    # =====================================================

    if opportunities is None:

        print(
            "WARNING: search_opportunities "
            "returned None"
        )

        opportunities = []

    # =====================================================
    # NO RESULTS
    # =====================================================

    if not opportunities:

        print(
            "\nNo matching opportunities found."
        )

        return {

            "total": 0,

            "results": [],

            "message":
            (
                "No matching opportunities found. "
                "Try different skills, location, "
                "or opportunity type."
            )
        }

    print(
        "\nOpportunities found:",
        len(opportunities)
    )

    # =====================================================
    # KEEP TOP 5
    # =====================================================

    relevant_jobs = opportunities[:5]

    # =====================================================
    # AI ANALYSIS
    # =====================================================

    # Only analyze first 3 jobs with AI
    # to reduce API usage.

    ai_jobs = relevant_jobs[:3]

    print(
        "Jobs selected for AI analysis:",
        len(ai_jobs)
    )

    results = []

    for index, job in enumerate(
        relevant_jobs
    ):

        print(
            "\n------------------------------------"
        )

        print(
            "Processing:",
            job.get(
                "title",
                "Unknown Job"
            )
        )

        # =================================================
        # AI ANALYSIS
        # =================================================

        if index < 3:

            try:

                analysis = analyze_opportunity(

                    user_profile,

                    job
                )

                if not analysis:

                    analysis = (
                        "AI analysis is "
                        "currently unavailable."
                    )

            except Exception as e:

                print(
                    "Gemini failed:",
                    str(e)
                )

                analysis = (
                    "AI analysis is temporarily "
                    "unavailable for this opportunity. "
                    "The opportunity itself was found "
                    "successfully."
                )

        else:

            analysis = (
                "AI analysis was not generated "
                "for this opportunity to reduce "
                "API usage."
            )

        # =================================================
        # ADD RESULT
        # =================================================

        results.append(
            {
                "job": job,

                "ai_analysis": analysis
            }
        )

    # =====================================================
    # FINAL RESPONSE
    # =====================================================

    print(
        "\n===================================="
    )

    print(
        "Returning",
        len(results),
        "opportunities"
    )

    print(
        "===================================="
    )

    return {

        "total": len(results),

        "results": results
    }