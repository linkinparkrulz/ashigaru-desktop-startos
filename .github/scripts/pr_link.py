#!/usr/bin/env python3
"""Print a link that opens the bump pull request into the package repository.

Run by .github/workflows/upstream-watch.yml. GitHub fills the pull request's
title and description from the link's query. The link stays under a length
browsers and GitHub accept: past it, the quoted upstream release notes (which
the issue carries in full) are left out of the description.

Environment: PACKAGE_REPO (owner/name to open the pull request in),
GITHUB_REPOSITORY (owner/name holding the branch), BRANCH, VERSION, and BODY
(path of the description written by upstream_bump.py).
"""

import os
import urllib.parse

MAX_LEN = 7000


def main() -> None:
    owner, name = os.environ["GITHUB_REPOSITORY"].split("/")
    head = f"{owner}:{name}:{os.environ['BRANCH']}"
    head = urllib.parse.quote(head, safe=":/")
    base = f"https://github.com/{os.environ['PACKAGE_REPO']}/compare/main...{head}?expand=1"
    title = f"Update Ashigaru Desktop to {os.environ['VERSION']}"
    with open(os.environ["BODY"]) as f:
        body = f.read()
    url = f"{base}&{urllib.parse.urlencode({'title': title, 'body': body})}"
    if len(url) > MAX_LEN:
        short = body.split("<details>")[0].rstrip()
        short += "\n\nThe upstream release notes are on the release page linked above."
        url = f"{base}&{urllib.parse.urlencode({'title': title, 'body': short})}"
    print(url)


if __name__ == "__main__":
    main()
