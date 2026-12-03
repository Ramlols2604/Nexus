import json
import time
from dataclasses import dataclass

import requests

from nexus import config
from nexus.edgar import cache

MIN_GAP = 0.2
MAX_RETRIES = 3
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
ARCHIVES_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{file}"
FORM4_TYPES = ("4", "4/A")


@dataclass
class Filing:
    cik: str
    accession: str
    form: str
    filed_at: str
    primary_doc: str


class EdgarClient:
    def __init__(self, user_agent=None, cache_dir=cache.CACHE_DIR, sleep=time.sleep,
                 clock=time.monotonic, session=None):
        if user_agent is None:
            user_agent = config.EDGAR_USER_AGENT
        if not user_agent:
            raise ValueError("EDGAR_USER_AGENT is not set. Add it to .env, for example "
                             "'Your Name your@email.com'.")
        self.user_agent = user_agent
        self.cache_dir = cache_dir
        self.sleep = sleep
        self.clock = clock
        self.session = session or requests.Session()
        self.last_request = None

    def _wait(self):
        if self.last_request is not None:
            gap = MIN_GAP - (self.clock() - self.last_request)
            if gap > 0:
                self.sleep(gap)
        self.last_request = self.clock()

    def get(self, url):
        text = cache.read(url, self.cache_dir)
        if text is not None:
            return text
        for attempt in range(MAX_RETRIES + 1):
            self._wait()
            response = self.session.get(url, headers={"User-Agent": self.user_agent}, timeout=30)
            retryable = response.status_code == 429 or response.status_code >= 500
            if retryable and attempt < MAX_RETRIES:
                self.sleep(2 ** attempt)
                continue
            response.raise_for_status()
            cache.write(url, response.text, self.cache_dir)
            return response.text

    def list_form4_filings(self, cik):
        cik = str(cik).zfill(10)
        data = json.loads(self.get(SUBMISSIONS_URL.format(cik=cik)))
        # Older filings live in filings.files pages. Skipped for now.
        recent = data["filings"]["recent"]
        rows = zip(recent["accessionNumber"], recent["form"], recent["filingDate"],
                   recent["primaryDocument"])
        return [Filing(cik, accession, form, filed_at, primary_doc)
                for accession, form, filed_at, primary_doc in rows if form in FORM4_TYPES]


def filing_xml_url(filing):
    # primaryDocument can start with an xsl folder, which serves rendered HTML
    file = filing.primary_doc.split("/")[-1]
    return ARCHIVES_URL.format(cik=filing.cik.lstrip("0"),
                               accession=filing.accession.replace("-", ""), file=file)
