import json
from pathlib import Path
import pandas as pd
from src.sample_data import generate_benefits_csv
from src.profiler import profile_dataframe
from src.agent import generate_discovery_brief

def main():
    print("1. Generating sample messy benefits enrollment dataset...")
    csv_path = generate_benefits_csv()
    df = pd.read_csv(csv_path)

    print("2. Running deterministic data profiling...")
    profile = profile_dataframe(df)

    print("3. Generating AI Engineering Handoff Brief...")
    brief = generate_discovery_brief(profile)

    out_dir = Path("outputs/briefs")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "engineering_handoff_brief.json"
    out_file.write_text(
        json.dumps({"profile": profile, "brief": brief.model_dump()}, indent=2),
        encoding="utf-8",
    )

    print(f"\nExecutive Summary:\n{brief.executive_summary}")
    print(f"\nRecommended Grain & Keys:\n{brief.recommended_grain_and_keys}")
    print(f"\nSaved full discovery brief to: {out_file}")

if __name__ == "__main__":
    main()