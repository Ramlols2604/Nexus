import time

import requests

from nexus import config
from nexus.edgar import cache

MIN_GAP = 0.2
MAX_RETRIES = 3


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
