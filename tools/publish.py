#!/usr/bin/env python3
"""Publishes one edition of the evening news for the family TV.

Usage: publish.py EDITION.json CLIPS_DIR [--dry-run]

EDITION.json  the edition, as stored in the news app's database
CLIPS_DIR     the recordings, each named <asset id>.mp4, where the asset id is the
              last part of its address in the edition's "audio" field

Writes latest.json and audio/<date>/*.mp3 to the "live" branch. That branch always
holds a single commit, so old recordings don't pile up in the repository.
"""
import datetime, json, os, re, shutil, subprocess, sys, tempfile

REPO = "https://github.com/miracc/aktepe_evening_news"
RAW = "https://raw.githubusercontent.com/miracc/aktepe_evening_news/live/"
KEEP = ["id", "category", "headline", "dek", "place", "body", "simpler", "whyItMatters", "talkAbout",
        "sides", "parentFirst", "parentNote", "sources", "quiz"]

def main():
    edition, clips = json.load(open(sys.argv[1], encoding="utf8")), sys.argv[2]
    day = datetime.date.fromisoformat(edition["date"][:10])
    out = {k: v for k, v in edition.items() if k in ("date", "dayLabel", "title", "intro", "wordOfTheDay", "jokes")}
    out["shortDate"] = f"{day:%B} {day.day}"
    out["day"] = (day - datetime.date(1970, 1, 1)).days
    # Photos belong to their agencies, so they stay out of this public copy.
    fact = {k: v for k, v in edition["funFact"].items() if k in ("title", "text")}
    out["funFact"] = fact
    out["stories"] = []
    for s in edition["stories"]:
        s = {k: s[k] for k in KEEP if k in s}
        if s.get("parentNote"):
            s["parentNote"] = re.sub(r"\s*The photo shows.*$", "", s["parentNote"])
        s["sources"] = [{"name": x["name"]} for x in s.get("sources", [])]
        s.setdefault("sides", [])
        assert 0 <= s["quiz"]["answer"] < len(s["quiz"]["options"]), s["id"]
        out["stories"].append(s)

    site = tempfile.mkdtemp()
    folder = f"audio/{day}"
    os.makedirs(f"{site}/{folder}")
    audio, missing = {}, []
    for s in out["stories"]:
        assert re.fullmatch(r"[a-z0-9-]+", s["id"]), s["id"]
        made = {}
        for kind in ("full", "simple"):
            address = ((edition.get("audio") or {}).get(s["id"]) or {}).get(kind)
            clip = address and os.path.join(clips, address.rsplit("/", 1)[-1] + ".mp4")
            if not clip or not os.path.exists(clip):
                missing.append(f"{s['id']}-{kind}")
                continue
            name = f"{folder}/{s['id']}-{kind}.mp3"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", clip, "-vn", "-ac", "1", "-ar", "44100",
                            "-b:a", "64k", f"{site}/{name}"], check=True)
            made[kind] = RAW + name
        if len(made) == 2:
            audio[s["id"]] = made
    if audio:
        out["audio"] = audio
    json.dump(out, open(f"{site}/latest.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)

    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(site) for f in fs)
    print(f"{day}: {len(out['stories'])} stories, {len(audio)} read aloud, {size / 1e6:.1f} MB. Missing clips: {missing or 'none'}")
    if "--dry-run" in sys.argv:
        print(site)
        return
    git = lambda *a: subprocess.run(["git", "-C", site, *a], check=True)
    git("init", "-q", "-b", "live")
    git("add", "-A")
    git("commit", "-q", "-m", f"Edition for {day}")
    git("push", "--force", REPO, "live")
    shutil.rmtree(site)
    print("Published.")

main()
