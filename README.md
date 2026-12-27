# AI Data Discovery & Engineering Handoff Agent

An AI-assisted data discovery application that profiles messy client CSV data, identifies data quality and governance risks, and produces a structured engineering handoff brief.

The project separates deterministic Pandas profiling from OpenAI synthesis. Pandas calculates row counts, nulls, uniqueness, duplicates, date anomalies, negative values, key candidates, and benefits-domain rules. GPT-4o then turns that verified profile into a Pydantic-structured brief for data engineers and stakeholders.

## Stakeholder Pain Points

- Reduces the manual effort required to inspect unfamiliar client datasets before ETL development.
- Highlights nulls, duplicate rows, mixed formats, candidate keys, domain anomalies, and PII concerns consistently.
- Separates verified statistical findings from AI-generated clarification questions and engineering recommendations.
- Produces a reusable JSON brief and an interactive Streamlit handoff workspace.

## Features

- Upload a CSV or load a generated benefits-enrollment sample dataset
- Profile every column for dtype, null count, uniqueness, sample values, and numeric ranges
- Check candidate primary keys, duplicate rows, and benefits-domain rules
- Detect negative contributions, family-tier inconsistencies, and effective dates before hire dates
- Identify mixed date formats
- Generate PII and governance alerts
- Produce prioritized data quality flags with severity, impact, and remediation
- Recommend the data grain, primary key, casting changes, and client clarification questions
- Export the complete profile and brief as JSON

## How It Works

1. The application loads a user-provided CSV or generates `benefits_enrollment.csv`.
2. `src/profiler.py` performs deterministic Pandas profiling.
3. `src/agent.py` sends the verified profile to GPT-4o.
4. Pydantic validates the generated engineering handoff brief.
5. Streamlit displays KPIs, quality flags, column statistics, key checks, clarification questions, and raw JSON.
6. The complete result is saved to `outputs/briefs/engineering_handoff_brief.json`.

All counts and anomaly findings come from the deterministic profiling step. The LLM is restricted to interpreting the supplied profile and preparing engineering-oriented recommendations.

## Architecture

![Architecture Diagram](./Architecture-Diagram.png)

## Project Structure

```text
ai-data-discovery-agent/
├── app.py
├── environment.yml
├── .env.example
├── .gitignore
├── data/
│   └── raw/
│       └── benefits_enrollment.csv
├── src/
│   ├── agent.py
│   ├── main.py
│   ├── profiler.py
│   ├── sample_data.py
│   └── __init__.py
└── outputs/
    └── briefs/
        ├── engineering_handoff_brief.json
        ├── AI-DD-N-EHA-Raw-JSON-Export.pdf
        ├── AI-DD-N-EHA-Quality-Flags-Governance.pdf
        ├── AI-DD-N-EHA-Column-Profiling-Table.pdf
        └── AI-DD-N-EHA-Client-Questions-Casting.pdf
```

## Requirements

- Conda or Miniconda
- Python 3.11
- An OpenAI API key

## Setup

Clone the repository and enter the project directory:

```bash
git clone https://github.com/vrrgithub1/ai-data-discovery-agent.git
cd ai-data-discovery-agent
```

Create and activate the Conda environment:

```bash
conda env create -f environment.yml
conda activate env-data-discovery
```

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_openai_api_key_here
```

The `.env` file is ignored by Git.

## Run the CLI Workflow

```bash
python -m src.main
```

The CLI generates the sample benefits CSV, profiles it, creates the AI handoff brief, and writes:

```text
outputs/briefs/engineering_handoff_brief.json
```

## Launch the Streamlit Dashboard

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

You can:

1. Upload a CSV using the sidebar.
2. Select **Load Sample Benefits CSV** to load the generated sample.
3. Review the deterministic data preview before invoking GPT-4o.
4. Select **Run AI Discovery Agent** to generate the engineering brief.

The dashboard includes:

- Row and column counts
- Duplicate-row count
- Domain-quality flag count
- Executive summary
- Recommended grain and candidate primary keys
- Prioritized quality flags
- PII and governance alerts
- Column profile statistics
- Key checks and domain anomalies
- Client clarification questions
- Schema and casting notes
- Downloadable JSON output

## Sample Findings

The latest generated sample contains 247 enrollment rows and 10 columns.

| Check | Finding |
|---|---:|
| Duplicate rows | 0 |
| Employee ID unique | No |
| Employee ID plus plan type unique | Yes |
| Negative contributions | 3 |
| Family tier with zero dependents | 2 |
| Effective dates before hire dates | 4 |
| Mixed effective-date formats | 1 |

The generated brief recommends:

- Grain: one employee enrollment per benefits plan type
- Primary key candidate: `employee_id + plan_type`
- `hire_date`, `dob`, and `effective_date` casting to consistent date types
- `ssn_last4` handling as a string and restricted PII field
- Review of negative contributions and inconsistent effective dates
- Clarification from the client before ETL implementation

## Generated Reports

- [Raw JSON & Export](./outputs/briefs/AI-DD-N-EHA-Raw-JSON-Export.pdf)
- [Quality Flags & Governance](./outputs/briefs/AI-DD-N-EHA-Quality-Flags-Governance.pdf)
- [Column Profiling Table](./outputs/briefs/AI-DD-N-EHA-Column-Profiling-Table.pdf)
- [Client Questions & Casting](./outputs/briefs/AI-DD-N-EHA-Client-Questions-Casting.pdf)
- [Latest Engineering Handoff JSON](./outputs/briefs/engineering_handoff_brief.json)

## Technologies

- Python 3.11
- Pandas
- NumPy
- DuckDB
- OpenAI GPT-4o
- Pydantic
- python-dotenv
- Streamlit
- Plotly

## Next Steps / Limitations

- This project uses a synthetic benefits dataset and does not connect to a client data warehouse.
- Production use would add secure file storage, controlled data ingestion, and warehouse or object-storage connectivity.
- PII handling should include masking, encryption, access control, retention rules, and audit logging.
- Domain rules should be configurable by client and industry rather than embedded in the profiler.
- Expand `pytest` coverage for column profiling, key checks, domain anomalies, Pydantic output, and dashboard state behavior.
