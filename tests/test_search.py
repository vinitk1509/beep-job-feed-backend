import copy
from jobfeed.feed import search


SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme",
        "city": "pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "Frontend Developer",
        "company": "Beta",
        "city": "bangalore",
        "experience": "Fresher",
        "posted_on": "2026-11-15",
        "url": "https://x/2",
    },
    {
        "id": "3",
        "title": "Senior Data Analyst",
        "company": "Gamma",
        "city": "Pune",
        "experience": "3-5 years",
        "posted_on": "2026-11-20",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Backend Intern",
        "company": "Delta",
        "city": "Gurugram",
        "experience": "Internship",
        "posted_on": "2026-11-12",
        "url": "https://x/4",
    },
    {
        "id": "5",
        "title": "Data Analyst",
        "company": "Acme",
        "city": "PUNE",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-01",
        "url": "https://x/1?utm_source=feed",
    },
]


def test_fresher_only_default():
    res = search(SAMPLE_JOBS)
    ids = [j["id"] for j in res]
    assert "3" not in ids
    assert set(ids) == {"1", "2", "4"}


def test_non_fresher_inclusion():
    res = search(SAMPLE_JOBS, fresher_only=False)
    ids = [j["id"] for j in res]
    assert "3" in ids
    assert len(res) == 4  # id 5 is deduped with id 1


def test_city_filtering_and_case_insensitive():
    res = search(SAMPLE_JOBS, city="  PUNE ")
    assert [j["id"] for j in res] == ["1"]
    assert res[0]["city"] == "Pune"


def test_city_aliases():
    res_blr = search(SAMPLE_JOBS, city="Bangalore")
    assert [j["id"] for j in res_blr] == ["2"]
    assert res_blr[0]["city"] == "Bengaluru"

    res_ggn = search(SAMPLE_JOBS, city="gurgaon")
    assert [j["id"] for j in res_ggn] == ["4"]
    assert res_ggn[0]["city"] == "Gurugram"


def test_role_substring_and_case_insensitive():
    res = search(SAMPLE_JOBS, role_contains="DATA")
    assert [j["id"] for j in res] == ["1"]

    res_all = search(SAMPLE_JOBS, role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in res_all] == ["3", "1"]


def test_combined_filters():
    res = search(SAMPLE_JOBS, city="pune", role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in res] == ["3", "1"]


def test_empty_and_whitespace_filters():
    assert search(SAMPLE_JOBS, city="", role_contains="   ") == search(SAMPLE_JOBS)
    assert search(SAMPLE_JOBS, city="   ", role_contains=None) == search(SAMPLE_JOBS)


def test_empty_input():
    assert search([]) == []


def test_newest_first_sorting_and_invalid_dates():
    jobs = [
        {"id": "old", "title": "Dev", "company": "A", "city": "Pune", "experience": "0-1 yrs", "posted_on": "2026-11-01"},
        {"id": "bad", "title": "Dev", "company": "B", "city": "Pune", "experience": "0-1 yrs", "posted_on": "not-a-date"},
        {"id": "new", "title": "Dev", "company": "C", "city": "Pune", "experience": "0-1 yrs", "posted_on": "2026-11-25"},
        {"id": "missing", "title": "Dev", "company": "D", "city": "Pune", "experience": "0-1 yrs"},
        {"id": "mid", "title": "Dev", "company": "E", "city": "Pune", "experience": "0-1 yrs", "posted_on": "2026-11-10"},
    ]
    res = search(jobs)
    assert [j["id"] for j in res] == ["new", "mid", "old", "bad", "missing"]


def test_input_immutability():
    original = copy.deepcopy(SAMPLE_JOBS)
    _ = search(original, city="bangalore", fresher_only=False)
    assert original == SAMPLE_JOBS
