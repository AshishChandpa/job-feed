from jobfeed.feed import load, fresher_feed, dedupe, search, canonical_url

JOB = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune",
       "experience": "Fresher", "posted_on": "2026-11-10", "url": "https://x/1"}

def job(**kw):
    return dict(JOB, **kw)


def test_canonical_url_drops_only_tracking_params():
    assert canonical_url("https://x/1?utm_source=feed&utm_medium=a") == "https://x/1"
    assert canonical_url("https://x/1?id=7&ref=mail") == "https://x/1?id=7"


def test_dedupe_keeps_different_posts_with_same_company_title_city():
    # Same company/title/city but different links = two real openings (like J001 and J271).
    assert len(dedupe([job(), job(url="https://x/2")])) == 2


def test_dedupe_merges_city_aliases():
    assert len(dedupe([job(city="bangalore"), job(city="Bengaluru")])) == 1


def test_fresher_feed_normalizes_city_and_drops_seniors():
    feed = fresher_feed([job(city="PUNE"), job(experience="3-5 years", url="https://x/2")])
    assert [j["city"] for j in feed] == ["Pune"]


def test_search_filters_city_alias_and_title_case_insensitively():
    jobs = [job(city="delhi", title="DATA ANALYST", url="https://x/1"),
            job(city="New Delhi", title="Sales Executive", url="https://x/2"),
            job(city="Pune", title="Data Analyst", url="https://x/3")]
    found = search(jobs, city="Delhi", role_contains="analyst")
    assert [j["url"] for j in found] == ["https://x/1"]
    assert found[0]["city"] == "New Delhi"


def test_search_sorts_newest_first_and_respects_fresher_only():
    jobs = [job(posted_on="2026-11-01", url="https://x/1"),
            job(posted_on="2026-11-20", url="https://x/2"),
            job(posted_on="2026-11-30", url="https://x/3", experience="5+ years")]
    assert [j["posted_on"] for j in search(jobs)] == ["2026-11-20", "2026-11-01"]
    assert [j["posted_on"] for j in search(jobs, fresher_only=False)] == ["2026-11-30", "2026-11-20", "2026-11-01"]


def test_search_with_no_filters_on_real_data():
    jobs = load()
    feed = search(jobs)
    assert len(feed) == 206  # 325 posts, 25 tracking-link copies, 94 non-freshers
    assert all(j["posted_on"] >= k["posted_on"] for j, k in zip(feed, feed[1:]))
    assert search(jobs, city="  ", role_contains="") == feed  # blank filters = no filter
