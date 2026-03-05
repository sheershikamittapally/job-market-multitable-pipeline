from .config import TABLE_PATHS
from .io import load_csv
from .validate import check_primary_key, check_foreign_key_coverage
from .pipeline import build_master_jobs


def main():
    # Load tables (use nrows for big ones during development)
    postings = load_csv(TABLE_PATHS["postings"], nrows=50_000)  # keep for PK check speed
    postings_ids = load_csv(TABLE_PATHS["postings"], usecols=["job_id"])  # full list of job_ids for FK checks
    companies = load_csv(TABLE_PATHS["companies"])
    job_skills = load_csv(TABLE_PATHS["job_skills"])
    skills = load_csv(TABLE_PATHS["skills"])
    salaries = load_csv(TABLE_PATHS["salaries"])
    master = build_master_jobs(TABLE_PATHS)

    # print("\n=== PRIMARY KEY CHECKS ===")
    # print(check_primary_key(postings, "job_id"))
    # print(check_primary_key(companies, "company_id"))
    # print(check_primary_key(job_skills, ["job_id", "skill_abr"]))
    # print(master.shape)

    # Detect skill key column in skills table
    # possible_skill_keys = ["skill_abr", "skill_abbr", "skill", "skill_name"]
    # skill_key = next((c for c in possible_skill_keys if c in skills.columns), None)
    # if skill_key is None:
        # print("\n[WARN] Could not find a skill key column in skills table. Columns are:")
        # print(list(skills.columns))
        # return

    # print("\n=== FOREIGN KEY COVERAGE CHECKS ===")
    # print(check_foreign_key_coverage(job_skills, "job_id", postings_ids, "job_id"))
    # print(check_foreign_key_coverage(job_skills, "skill_abr", skills, skill_key))

    # salaries coverage (only if salaries has job_id)
    # if "job_id" in salaries.columns:
        # print(check_foreign_key_coverage(salaries, "job_id", postings_ids, "job_id"))
    # else:
        # print("\n[INFO] salaries table does not have job_id column (we’ll inspect later).")


if __name__ == "__main__":
    main()