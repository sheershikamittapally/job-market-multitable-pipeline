import pandas as pd

def build_master_jobs(table_paths: dict) -> pd.DataFrame:
    
    print("Initializing job market pipeline...")

    print("Loading postings table...")

    postings_base = pd.read_csv(table_paths["postings"], usecols=[
        "job_id",
        "company_id",
        "title",
        "formatted_experience_level",
        "formatted_work_type",
        "remote_allowed",
        "location",
        "zip_code",
        "fips",
        "listed_time",
        "original_listed_time",
        "normalized_salary"
    ])

    print("Loading companies table...")

    companies_base = pd.read_csv(table_paths["companies"], usecols=[
        "company_id",
        "name",
        "description",
        "company_size",
        "city",
        "state",
        "country"
    ])

    rows_before_join = len(postings_base)

    print("Joining company data...")

    postings_companies_df = postings_base.merge(companies_base, on="company_id", how="left")

    rows_after_join = len(postings_companies_df)

    if rows_after_join != rows_before_join:
        print("WARNING: row count changed after join")

    print("Loading salaries table...")

    salaries = pd.read_csv(table_paths["salaries"], usecols=[
        "job_id",
        "min_salary",
        "med_salary",
        "max_salary",
        "pay_period",
        "currency",
        "compensation_type"
    ])

    rows_before_salary_join = len(postings_companies_df)

    print("Joining salary data...")

    postings_companies_salaries_df = postings_companies_df.merge(salaries, on="job_id", how="left")

    rows_after_salary_join = len(postings_companies_salaries_df)

    if rows_after_join != rows_before_join:
        print("WARNING: row count changed after join")
    
    print("Loading job skills table...")

    job_skills = pd.read_csv(table_paths["job_skills"], usecols=[
        "job_id",
        "skill_abr"
    ])

    print("Aggregating job skills...")

    skills_agg = (
    job_skills
    .groupby("job_id")
    .agg(
        skill_count=("skill_abr", "size"),
        skill_list=("skill_abr", lambda s: ",".join(sorted(set(s))))
    )
    .reset_index()
    )

    rows_before_skills_join = len(postings_companies_salaries_df)

    print("Joining job skills data...")

    master_df = postings_companies_salaries_df.merge(skills_agg, on="job_id", how="left")

    rows_after_skills_join = len(master_df)

    if rows_after_skills_join != rows_before_skills_join:
        print("WARNING: row count changed after join")

    print("\n=== FEATURE ENGINEERING ===")
    master_df["is_remote"] = master_df["remote_allowed"].fillna(0).astype(int)
    master_df["salary_range"] = master_df["max_salary"] - master_df["min_salary"]
    
    print("\n Running QA checks...")

    print("\n=== QA SUMMARY ===")
    print(qa_summary(master_df))

    from .config import OUTPUT_PATHS
    master_df.to_csv(OUTPUT_PATHS["master_jobs"], index=False)

    print("\n Saved dataset → data/processed/master_jobs.csv")
    print("Pipeline complete.")

    return master_df

def qa_summary(df) -> dict:
    summary = {
        "total_jobs": len(df),
        "pct_with_company_match": df["name"].notna().mean(),
        "pct_with_salary_match": df["min_salary"].notna().mean(),
        "pct_with_skills_match": df["skill_count"].notna().mean(),
        "avg_skill_count_when_present": df["skill_count"].dropna().mean()
    }

    return summary