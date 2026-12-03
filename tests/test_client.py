from pathlib import Path

import pytest

from nexus.edgar.client import EdgarClient, Filing, filing_xml_url

FIXTURES = Path(__file__).resolve().parents[1] / "data" / "fixtures"


class FakeResponse:
    def __init__(self, status_code=200, text="ok"):
        self.status_code = status_code
        self.text = text

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, headers=None, timeout=None):
        self.calls.append((url, headers))
        return self.responses.pop(0)


class FakeTime:
    def __init__(self):
        self.now = 0.0
        self.sleeps = []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def make_client(tmp_path, responses):
    fake_time = FakeTime()
    session = FakeSession(responses)
    client = EdgarClient(user_agent="Test Name test@example.com", cache_dir=tmp_path,
                         sleep=fake_time.sleep, clock=fake_time.clock, session=session)
    return client, session, fake_time


def test_cache_hit_makes_no_network_call(tmp_path):
    client, session, _ = make_client(tmp_path, [FakeResponse(text="hello")])
    assert client.get("https://example.com/a") == "hello"
    assert client.get("https://example.com/a") == "hello"
    assert len(session.calls) == 1


def test_network_calls_are_at_least_0_2_seconds_apart(tmp_path):
    client, session, fake_time = make_client(tmp_path, [FakeResponse(), FakeResponse()])
    times = []
    original_get = session.get

    def timed_get(url, headers=None, timeout=None):
        times.append(fake_time.now)
        return original_get(url, headers, timeout)

    session.get = timed_get
    client.get("https://example.com/a")
    client.get("https://example.com/b")
    assert times[1] - times[0] >= 0.2


def test_missing_user_agent_raises(tmp_path):
    with pytest.raises(ValueError, match="EDGAR_USER_AGENT"):
        EdgarClient(user_agent="", cache_dir=tmp_path)


def test_user_agent_is_sent(tmp_path):
    client, session, _ = make_client(tmp_path, [FakeResponse()])
    client.get("https://example.com/a")
    assert session.calls[0][1]["User-Agent"] == "Test Name test@example.com"


def test_429_then_200_retries_and_succeeds(tmp_path):
    client, session, _ = make_client(tmp_path, [FakeResponse(429), FakeResponse(text="done")])
    assert client.get("https://example.com/a") == "done"
    assert len(session.calls) == 2


def test_other_errors_raise_without_retry(tmp_path):
    client, session, _ = make_client(tmp_path, [FakeResponse(404)])
    with pytest.raises(RuntimeError):
        client.get("https://example.com/a")
    assert len(session.calls) == 1


def test_list_form4_filings_filters_other_forms(tmp_path):
    text = (FIXTURES / "submissions_sample.json").read_text()
    client, session, _ = make_client(tmp_path, [FakeResponse(text=text)])
    filings = client.list_form4_filings(320193)
    assert session.calls[0][0] == "https://data.sec.gov/submissions/CIK0000320193.json"
    assert [f.form for f in filings] == ["4", "4/A", "4", "4"]
    assert filings[0] == Filing("0000320193", "0001140361-24-000001", "4", "2024-03-01",
                                "xslF345X05/wk-form4_1709300000.xml")


def test_filing_xml_url_strips_xsl_folder():
    filing = Filing("0000320193", "0001140361-24-000001", "4", "2024-03-01",
                    "xslF345X05/wk-form4_1709300000.xml")
    assert filing_xml_url(filing) == (
        "https://www.sec.gov/Archives/edgar/data/320193/000114036124000001/"
        "wk-form4_1709300000.xml")


def test_filing_xml_url_keeps_plain_name():
    filing = Filing("0000320193", "0001140361-23-000006", "4", "2023-12-20", "a.xml")
    assert filing_xml_url(filing).endswith("/000114036123000006/a.xml")
