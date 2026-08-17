import asyncio
from app.infrastructure.jobs.aggregated_jobs_client import AggregatedJobsClient
from app.services.job_matcher import JobMatcher
from app.domain.entities.profile_analysis import ProfileScore, ScoreDimension

async def test_sources():
    print("Testing AggregatedJobsClient...")
    client = AggregatedJobsClient()
    jobs = await client.search(query="Python FastAPI", location="remote")
    print(f"Found {len(jobs)} total jobs across all sources.")
    
    sources = set(j.source for j in jobs)
    print(f"Sources represented: {sources}")
    for j in jobs[:5]:
        print(f"- [{j.source}] {j.title} @ {j.company} (Remote: {j.is_remote}, Salary: {j.salary_min}-{j.salary_max} {j.salary_currency})")

    matcher = JobMatcher(jobs_client=client)
    dummy_score = ProfileScore(
        overall=80.0,
        languages=ScoreDimension(score=85.0, weight=0.2, label="Languages"),
        activity=ScoreDimension(score=75.0, weight=0.2, label="Activity"),
        code_quality=ScoreDimension(score=80.0, weight=0.2, label="Quality"),
        technology_breadth=ScoreDimension(score=85.0, weight=0.2, label="Breadth"),
        architecture=ScoreDimension(score=70.0, weight=0.1, label="Architecture"),
        code_language=ScoreDimension(score=80.0, weight=0.1, label="Language"),
        seniority_label="Junior Developer",
        recommended_roles=["Backend Developer", "Fullstack Developer"],
        search_keywords=["Python", "FastAPI", "React", "Django"],
    )

    matched_items, total_count = await matcher.find_matches(score=dummy_score, location="remote", page=1, page_size=6)
    print(f"\nTested find_matches: Found {total_count} total matches, page 1 has {len(matched_items)} items.")
    for item in matched_items:
        print(f"  Match {item.match_score}%: {item.title} @ {item.company} [{item.source}]")

asyncio.run(test_sources())
