import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()

class QualityFlag(BaseModel):
    severity: str = Field(description="HIGH, MEDIUM, or LOW")
    issue: str
    impact: str
    recommended_fix: str

class EngineeringHandoffBrief(BaseModel):
    executive_summary: str = Field(description="2-3 sentences summarizing dataset readiness for Data Engineering.")
    recommended_grain_and_keys: str = Field(description="What uniquely identifies one row and recommended primary key.")
    schema_and_casting_notes: list[str]
    data_quality_flags: list[QualityFlag]
    pii_and_governance_alerts: list[str]
    client_clarification_questions: list[str]

def generate_discovery_brief(profile: dict) -> EngineeringHandoffBrief:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found. Check your .env file.")

    client = OpenAI(api_key=api_key)

    prompt = f"""
    You are a Senior AI-Powered Business Analytics Consultant preparing a Data Discovery & Engineering
    Handoff Brief for a client's employee benefits enrollment dataset.

    Review the deterministic profiling summary below:
    {profile}

    Produce a clear, actionable brief covering:
    1. Table grain and candidate primary keys
    2. Schema & type-casting recommendations
    3. Prioritized data quality flags (HIGH / MEDIUM / LOW)
    4. PII / governance alerts requiring masking or restricted access
    5. Plain-English clarification questions to take back to the client before building ETL pipelines.

    Base every single count and statistic strictly on the profile above.
    """

    response = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You produce accurate, engineering-ready data discovery briefs."},
            {"role": "user", "content": prompt},
        ],
        response_format=EngineeringHandoffBrief,
    )
    return response.choices[0].message.parsed