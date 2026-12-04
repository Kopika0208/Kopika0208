# -*- coding: utf-8 -*-
"""Pull live profile numbers from the GitHub GraphQL API into assets/data.json.

Env:
  GITHUB_TOKEN    required. In Actions, secrets.GITHUB_TOKEN works; a classic
                  PAT with read:user gives a more complete contribution count.
  PROFILE_LOGIN   the username to read. Defaults to Kopika0208.

Only the GitHub API is contacted; nothing else leaves the runner.
"""
import os, sys, json, io, datetime, urllib.request, urllib.error

LOGIN = os.environ.get("PROFILE_LOGIN") or "Kopika0208"
TOKEN = os.environ.get("GITHUB_TOKEN") or ""
HERE  = os.path.dirname(os.path.abspath(__file__))
OUT   = os.path.join(os.path.dirname(HERE), "assets", "data.json")

QUERY = """
query($login:String!) {
  user(login:$login) {
    login
    followers { totalCount }
    allRepos: repositories(privacy:PUBLIC, ownerAffiliations:OWNER) { totalCount }
    repositories(first:100, privacy:PUBLIC, ownerAffiliations:OWNER, isFork:false,
                 orderBy:{field:STARGAZERS, direction:DESC}) {
      nodes {
        name description stargazerCount pushedAt isArchived
        primaryLanguage { name color }
        repositoryTopics(first:6) { nodes { topic { name } } }
        languages(first:12, orderBy:{field:SIZE, direction:DESC}) {
          totalSize
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

def graphql():
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": "bearer " + TOKEN,
                 "Content-Type": "application/json",
                 "User-Agent": "profile-readme-generator"})
    with urllib.request.urlopen(req, timeout=45) as r:
        payload = json.loads(r.read().decode("utf-8"))
    if payload.get("errors"):
        raise SystemExit("GraphQL error: %s" % json.dumps(payload["errors"])[:500])
    return payload["data"]["user"]

def ago(iso):
    if not iso:
        return ""
    then = datetime.datetime.strptime(iso[:10], "%Y-%m-%d").date()
    days = (datetime.date.today() - then).days
    if days < 1:   return "updated today"
    if days < 30:  return "updated %dd ago" % days
    if days < 365: return "updated %dmo ago" % max(1, days//30)
    y = days//365
    return "updated %dy ago" % y

def longest_streak(weeks):
    days = [d for w in weeks for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        best = max(best, cur)
    return best

def main():
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN is not set")
    u = graphql()
    repos = [r for r in u["repositories"]["nodes"] if not r["isArchived"]]

    totals = {}
    colors = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            totals[n] = totals.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"] or "#8b949e"
    grand = sum(totals.values()) or 1
    languages = [{"name": n, "pct": int(round(100.0*s/grand)), "color": colors[n]}
                 for n, s in sorted(totals.items(), key=lambda kv: -kv[1])][:5]

    out_repos = []
    for r in sorted(repos, key=lambda r: (-r["stargazerCount"], r["name"])):
        size = r["languages"]["totalSize"] or 0
        edges = r["languages"]["edges"]
        pct = int(round(100.0*edges[0]["size"]/size)) if (edges and size) else 100
        prim = r["primaryLanguage"] or {}
        out_repos.append({
            "name": r["name"],
            "description": r["description"] or "",
            "stars": r["stargazerCount"],
            "topics": [t["topic"]["name"] for t in r["repositoryTopics"]["nodes"]][:3],
            "pct": pct,
            "color": prim.get("color") or "#58a6ff",
            "language": prim.get("name") or "",
            "updated": ago(r["pushedAt"]),
        })

    cal = u["contributionsCollection"]["contributionCalendar"]
    data = {
        "login": u["login"],
        "handle": "@" + u["login"],
        "repo_count": u["allRepos"]["totalCount"],
        "star_count": sum(r["stargazerCount"] for r in repos),
        "followers": u["followers"]["totalCount"],
        "contributions": cal["totalContributions"],
        "longest_streak": longest_streak(cal["weeks"]),
        "generated": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "languages": languages,
        "repos": out_repos,
    }

    # `links` and `featured` are yours to curate, so they survive every refresh.
    try:
        with io.open(OUT, encoding="utf-8") as f:
            prev = json.load(f)
        data["links"] = prev.get("links", [])
        data["featured"] = prev.get("featured", [])
    except Exception:
        data["links"] = [{"label": "GitHub", "handle": "@" + u["login"],
                          "url": "https://github.com/" + u["login"]}]
        data["featured"] = []

    with io.open(OUT, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print("wrote %s  (%d repos listed, %d public, %d stars, %d contributions, streak %d)"
          % (OUT, len(out_repos), data["repo_count"], data["star_count"],
             data["contributions"], data["longest_streak"]))

if __name__ == "__main__":
    main()
