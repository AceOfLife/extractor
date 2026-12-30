import random

# Geographic terms used to anchor the query
GEO_TERMS = {
    "usa": ["USA", "United States"],
    "uk": ["UK", "United Kingdom"],
    "canada": ["Canada"],
    "europe": ["Europe"],
    "asia": ["Asia"],
}

# Each template contains at least one quoted directory phrase.
# Quoted phrases force the search engine to match pages whose title
# or content actually contains that phrase, which is what worked before.
QUERY_TEMPLATES = [
    '"{geo}" association "membership directory"',
    '"{geo}" association "member directory"',
    '"{geo}" chamber of commerce "member directory"',
    '"{geo}" chamber of commerce "membership directory"',
    '"{geo}" "membership directory"',
    '"{geo}" "member directory"',
    '"{geo}" association "members list"',
    '"{geo}" trade association "member directory"',
    '"{geo}" professional association "member directory"',
    '"{geo}" "directory of members" association',
    '"{geo}" association "find a member"',
    '"{geo}" chamber "business directory"',
    '"{geo}" association "staff directory"',
    '"{geo}" association "board of directors" contact',
    '"{geo}" "member directory" email',
    '"{geo}" "membership directory" contact',
]


def make_name_query(region: str, mode: str = "full") -> dict:
    """Build a quoted directory query anchored to a geographic term."""
    region_key = (region or "usa").lower()
    geo = random.choice(GEO_TERMS.get(region_key, GEO_TERMS["usa"]))
    template = random.choice(QUERY_TEMPLATES)
    query = template.format(geo=geo)
    return {
        "region": region_key,
        "mode": mode,
        "query": query,
    }