from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import List, Optional

import httpx

from .schemas import RedditDoc

USER_AGENT = "ioie-research/0.1 by identity-opportunity-engine"
FIXTURE_PATH = Path(__file__).resolve().parent.parent / "fixtures" / "reddit_sample.json"


class RedditClient:
    """Reddit client that uses OAuth when creds are present, fixtures otherwise.

    Env vars:
      REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET  (script app)
      REDDIT_USERNAME, REDDIT_PASSWORD        (optional, for password grant)
    """

    def __init__(self) -> None:
        self.client_id = os.getenv("REDDIT_CLIENT_ID")
        self.client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        self.username = os.getenv("REDDIT_USERNAME")
        self.password = os.getenv("REDDIT_PASSWORD")
        self._token: Optional[str] = None
        self._token_expiry: float = 0.0

    @property
    def has_credentials(self) -> bool:
        return bool(self.client_id and self.client_secret)

    def _get_token(self, client: httpx.Client) -> str:
        if self._token and time.time() < self._token_expiry - 30:
            return self._token
        auth = (self.client_id or "", self.client_secret or "")
        if self.username and self.password:
            data = {
                "grant_type": "password",
                "username": self.username,
                "password": self.password,
            }
        else:
            data = {"grant_type": "client_credentials"}
        resp = client.post(
            "https://www.reddit.com/api/v1/access_token",
            data=data,
            auth=auth,
            headers={"User-Agent": USER_AGENT},
            timeout=20,
        )
        resp.raise_for_status()
        payload = resp.json()
        self._token = payload["access_token"]
        self._token_expiry = time.time() + payload.get("expires_in", 3600)
        return self._token

    def fetch(self, subreddits: List[str], post_limit: int) -> List[RedditDoc]:
        if not self.has_credentials or not subreddits:
            return load_fixture()

        docs: List[RedditDoc] = []
        per_sub = max(5, post_limit // max(len(subreddits), 1))
        with httpx.Client(timeout=30) as client:
            token = self._get_token(client)
            headers = {"Authorization": f"bearer {token}", "User-Agent": USER_AGENT}
            for sub in subreddits:
                try:
                    r = client.get(
                        f"https://oauth.reddit.com/r/{sub}/hot",
                        params={"limit": per_sub},
                        headers=headers,
                    )
                    r.raise_for_status()
                    listing = r.json().get("data", {}).get("children", [])
                except httpx.HTTPError:
                    continue
                for child in listing:
                    d = child.get("data", {})
                    if d.get("stickied"):
                        continue
                    doc = RedditDoc(
                        id=d.get("id", ""),
                        subreddit=sub,
                        title=d.get("title", ""),
                        body=d.get("selftext", "") or "",
                        score=int(d.get("score", 0) or 0),
                        num_comments=int(d.get("num_comments", 0) or 0),
                        url=f"https://reddit.com{d.get('permalink', '')}",
                    )
                    # Fetch a few top comments for emotional language.
                    try:
                        cr = client.get(
                            f"https://oauth.reddit.com/r/{sub}/comments/{doc.id}",
                            params={"limit": 5, "depth": 1, "sort": "top"},
                            headers=headers,
                        )
                        if cr.status_code == 200:
                            comments_listing = cr.json()
                            if len(comments_listing) > 1:
                                for c in comments_listing[1].get("data", {}).get("children", [])[:5]:
                                    body = c.get("data", {}).get("body")
                                    if body and body not in ("[deleted]", "[removed]"):
                                        doc.top_comments.append(body[:600])
                    except httpx.HTTPError:
                        pass
                    docs.append(doc)
        return docs or load_fixture()


def load_fixture() -> List[RedditDoc]:
    if not FIXTURE_PATH.exists():
        return []
    raw = json.loads(FIXTURE_PATH.read_text())
    return [RedditDoc(**d) for d in raw]
