import copy
import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from jobfeed.api import create_server
from jobfeed.feed import search


@pytest.fixture
def jobs():
    return [
        dict(id="1", company="Acme", title="Data Analyst", city="Bangalore",
             experience="0-2 yrs", posted_on="2026-11-01", url="https://example.com/1"),
        dict(id="2", company="ACME", title="DATA ANALYST", city="bengaluru",
             experience="0-2 yrs", posted_on="2026-11-01", url="https://example.com/1?utm_source=x"),
        dict(id="3", company="Beta", title="Junior Analyst", city="BENGALURU",
             experience="1-3 years", posted_on="2026-11-03", url="https://example.com/3"),
        dict(id="4", company="Gamma", title="Senior Analyst", city="Pune",
             experience="5+ years", posted_on="2026-11-04", url="https://example.com/4"),
        dict(id="5", company="Delta", title="Developer", city="PUNE",
             experience="Internship", posted_on="2026-11-02", url="https://example.com/5"),
    ]


def test_search_filters_sorts_dedupes_and_preserves_input(jobs):
    original = copy.deepcopy(jobs)
    result = search(jobs, city=" bangalore ", role_contains=" ANALYST ")
    assert [job["id"] for job in result] == ["3", "1"]
    assert all(job["city"] == "Bengaluru" for job in result)
    result[0]["title"] = "Changed"
    assert jobs == original


def test_search_defaults_and_experienced_roles(jobs):
    assert [job["id"] for job in search(jobs)] == ["3", "5", "1"]
    assert [job["id"] for job in search(jobs, fresher_only=False)] == ["4", "3", "5", "1"]
    assert search(jobs, city="Chennai") == []
    assert search(jobs, role_contains="unmatched") == []
    assert search([]) == []


@pytest.fixture
def api(tmp_path, jobs):
    path = tmp_path / "jobs.json"
    path.write_text(json.dumps(jobs), encoding="utf-8")
    server = create_server(port=0, data_path=path)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def test_api_search_and_json_response(api):
    with urlopen(api + "/jobs?city=Bangalore&q=ANALYST", timeout=5) as response:
        assert response.status == 200
        assert response.headers.get_content_type() == "application/json"
        assert [job["id"] for job in json.load(response)] == ["3", "1"]
    with urlopen(api + "/jobs?city=Pune&q=analyst&fresher_only=false", timeout=5) as response:
        assert [job["id"] for job in json.load(response)] == ["4"]
    with urlopen(api + "/jobs?city=Pune&q=analyst", timeout=5) as response:
        assert json.load(response) == []


@pytest.mark.parametrize("path,status", [("/missing", 404), ("/jobs?fresher_only=maybe", 400)])
def test_api_errors(api, path, status):
    with pytest.raises(HTTPError) as error:
        urlopen(api + path, timeout=5)
    with error.value as response:
        assert response.code == status
        assert "error" in json.load(response)
