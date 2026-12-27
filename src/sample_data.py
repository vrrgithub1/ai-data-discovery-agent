from pathlib import Path
import random
import pandas as pd

def generate_benefits_csv(output_path: str = "data/raw/benefits_enrollment.csv", seed: int = 42) -> Path:
    random.seed(seed)
    rows = []
    departments = ["Engineering", "Sales", "Operations", "Finance", "HR"]
    plans = [("Medical", 280.0), ("Dental", 45.0), ("Vision", 18.0)]
    tiers = ["Employee Only", "Employee + Spouse", "Family"]

    for emp_num in range(1001, 1101):
        emp_id = f"E-{emp_num}"
        dept = random.choice(departments)
        hire_date = f"202{random.randint(0, 5)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
        dob = f"19{random.randint(68, 99)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
        ssn_last4 = f"{random.randint(1000, 9999)}" if random.random() > 0.05 else None

        # Each employee enrolls in 1 to 3 plans (creates a composite-key grain!)
        selected_plans = random.sample(plans, k=random.randint(2, 3))
        for plan_type, base_cost in selected_plans:
            tier = random.choice(tiers)
            dep_count = 0 if tier == "Employee Only" else random.randint(1, 4)

            # Inject realistic messy client data issues
            eff_date = "2026-01-01"
            if random.random() < 0.08:
                eff_date = "01/01/2026"  # Mixed date format
            if random.random() < 0.03:
                eff_date = "2019-06-01"  # Effective date BEFORE hire date

            contribution = round(base_cost * (1 + 0.4 * dep_count), 2)
            if random.random() < 0.03:
                contribution = -abs(contribution)  # Negative deduction anomaly
            if tier == "Family" and random.random() < 0.06:
                dep_count = 0  # Business rule conflict

            rows.append({
                "employee_id": emp_id,
                "department": dept if random.random() > 0.04 else None,
                "hire_date": hire_date,
                "dob": dob,
                "ssn_last4": ssn_last4,
                "plan_type": plan_type,
                "coverage_tier": tier,
                "dependent_count": dep_count,
                "effective_date": eff_date,
                "employee_contribution": contribution,
            })

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    return out

if __name__ == "__main__":
    path = generate_benefits_csv()
    print(f"Generated sample dataset at: {path}")