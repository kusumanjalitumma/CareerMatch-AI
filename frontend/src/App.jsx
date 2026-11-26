import { useState } from "react";
import "./App.css";

function App() {
  const [opportunityType, setOpportunityType] =
    useState("Internship");

  const [skills, setSkills] = useState("");

  const [location, setLocation] = useState("");

  const [results, setResults] = useState([]);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const [searched, setSearched] = useState(false);

  // =====================================================
  // FIND OPPORTUNITIES
  // =====================================================

  const findOpportunities = async () => {
    setLoading(true);
    setError("");
    setResults([]);
    setSearched(true);

    const profile = {
      opportunityType: opportunityType,

      skills: skills
        .split(",")
        .map((skill) => skill.trim())
        .filter((skill) => skill !== ""),

      location: location.trim(),
    };

    console.log("Sending profile:", profile);

    // ===================================================
    // VALIDATION
    // ===================================================

    if (profile.skills.length === 0) {
      setError("Please enter at least one skill.");
      setLoading(false);
      return;
    }

    if (!profile.location) {
      setError("Please select a preferred location.");
      setLoading(false);
      return;
    }

    // ===================================================
    // SEND TO BACKEND
    // ===================================================

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/match",
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify(profile),
        }
      );

      if (!response.ok) {
        throw new Error(
          `Server error: ${response.status}`
        );
      }

      const data = await response.json();

      console.log("Backend response:", data);

      setResults(data.results || []);

      if (
        (!data.results ||
          data.results.length === 0) &&
        data.message
      ) {
        setError(data.message);
      }
    } catch (error) {
      console.error("Error:", error);

      setError(
        "Could not connect to the backend. " +
        "Make sure FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // UI
  // =====================================================

  return (
    <div className="app">

      <h1>
        CareerMatch AI
      </h1>

      <p>
        Find real opportunities that match
        your skills and interests.
      </p>

      {/* ================================================= */}
      {/* OPPORTUNITY TYPE */}
      {/* ================================================= */}

      <h3>
        What are you looking for?
      </h3>

      <div>

        <button
          onClick={() =>
            setOpportunityType("Internship")
          }
        >
          Internship
        </button>

        <button
          onClick={() =>
            setOpportunityType("Full-time Job")
          }
        >
          Full-time Job
        </button>

        <button
          onClick={() =>
            setOpportunityType("Part-time Job")
          }
        >
          Part-time Job
        </button>

        <button
          onClick={() =>
            setOpportunityType("Any Opportunity")
          }
        >
          Any Opportunity
        </button>

      </div>

      <p>
        <strong>
          Selected:
        </strong>{" "}
        {opportunityType}
      </p>

      {/* ================================================= */}
      {/* SKILLS */}
      {/* ================================================= */}

      <h3>
        Your Skills
      </h3>

      <p>
        Enter multiple skills separated
        by commas.
      </p>

      <input
        type="text"
        placeholder="e.g. Python, TensorFlow, React"
        value={skills}
        onChange={(e) =>
          setSkills(e.target.value)
        }
      />

      {/* ================================================= */}
      {/* LOCATION */}
      {/* ================================================= */}

      <h3>
        Preferred Location
      </h3>

      <select
        className="location-select"
        value={location}
        onChange={(e) => setLocation(e.target.value)}
      >
        <option value="">Select Location</option>

        <option value="Hyderabad">Hyderabad</option>
        <option value="Visakhapatnam">Visakhapatnam (Vizag)</option>
        <option value="Chennai">Chennai</option>
        <option value="Bengaluru">Bengaluru (Bangalore)</option>
        <option value="Pune">Pune</option>
        <option value="Mumbai">Mumbai</option>
        <option value="Delhi">Delhi</option>
        <option value="Delhi NCR">Delhi NCR</option>

        <option value="Andhra Pradesh">Andhra Pradesh</option>
        <option value="Telangana">Telangana</option>
        <option value="Tamil Nadu">Tamil Nadu</option>
        <option value="Karnataka">Karnataka</option>
        <option value="Maharashtra">Maharashtra</option>

        <option value="India">India</option>
        <option value="Remote">Remote</option>
        <option value="Worldwide">Worldwide</option>

        {/* Keep your existing international locations here */}
        <option value="USA">USA</option>
        <option value="UK">UK</option>
        <option value="New York">New York</option>
        <option value="Los Angeles">Los Angeles</option>
        <option value="San Francisco">San Francisco</option>
        <option value="Canada">Canada</option>
        <option value="Australia">Australia</option>
        <option value="Singapore">Singapore</option>
      </select>

      <br />
      <br />

      {/* ================================================= */}
      {/* SEARCH BUTTON */}
      {/* ================================================= */}

      <button
        onClick={findOpportunities}
        disabled={loading}
      >
        {loading
          ? "Finding Opportunities..."
          : "Find Opportunities"}
      </button>

      {/* ================================================= */}
      {/* ERROR */}
      {/* ================================================= */}

      {error && (
        <p
          style={{
            color: "red",
          }}
        >
          {error}
        </p>
      )}

      {/* ================================================= */}
      {/* LOADING */}
      {/* ================================================= */}

      {loading && (
        <p>
          Searching real opportunities
          and analyzing matches...
        </p>
      )}

      {/* ================================================= */}
      {/* RESULTS */}
      {/* ================================================= */}

      {!loading &&
        results.length > 0 && (

        <div>

          <h2>
            Matched Opportunities
          </h2>

          <p>
            Found {results.length}
            relevant opportunities.
          </p>

          {results.map(
            (item, index) => {

              const job = item.job;

              return (

                <div
                  key={index}
                >

                  <hr />

                  <h3>
                    {job.title}
                  </h3>

                  <p>
                    <strong>
                      Company:
                    </strong>{" "}
                    {job.company}
                  </p>

                  <p>
                    <strong>
                      Location:
                    </strong>{" "}
                    {job.location}
                  </p>

                  <p>
                    <strong>
                      Category:
                    </strong>{" "}
                    {job.category}
                  </p>

                  {/* MATCHED SKILLS */}

                  {job.matched_skills &&
                    job.matched_skills.length >
                      0 && (

                    <p>
                      <strong>
                        Matched Skills:
                      </strong>{" "}
                      {job.matched_skills.join(
                        ", "
                      )}
                    </p>

                  )}

                  {/* SCORE */}

                  <p>
                    <strong>
                      Relevance Score:
                    </strong>{" "}
                    {job.relevance_score}
                  </p>

                  {/* DESCRIPTION */}

                  <p>
                    <strong>
                      Description:
                    </strong>
                  </p>

                  <p
                    dangerouslySetInnerHTML={{
                      __html:
                        job.description,
                    }}
                  />

                  {/* AI ANALYSIS */}

                  <p>
                    <strong>
                      AI Analysis:
                    </strong>
                  </p>

                  <p>
                    {item.ai_analysis}
                  </p>

                  {/* APPLY */}

                  {job.url && (

                    <a
                      href={job.url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      🔗 View / Apply
                    </a>

                  )}

                </div>

              );

            }
          )}

        </div>

      )}

      {/* ================================================= */}
      {/* NO RESULTS */}
      {/* ================================================= */}

      {!loading &&
        searched &&
        results.length === 0 &&
        !error && (

        <p>
          No matching opportunities found.
          Try different skills, location,
          or opportunity type.
        </p>

      )}

      {/* ================================================= */}
      {/* INITIAL MESSAGE */}
      {/* ================================================= */}

      {!loading &&
        !searched &&
        !error && (

        <p>
          No results yet. Enter your skills
          and click Find Opportunities.
        </p>

      )}

    </div>
  );
}

export default App;