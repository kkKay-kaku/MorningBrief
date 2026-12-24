"""
Morning Brief auto-updater for GitHub Actions.

1. Detects the current slot (mon-tech / wed-edu / fri-global) using Taiwan time (UTC+8),
   unless TARGET_SLOT is explicitly provided via workflow_dispatch.
2. Fetches recent articles from public RSS feeds (BBC, CNN, Times Higher Education, The Economist).
3. Calls Gemini API (using GEMINI_API_KEY secret) to generate a B2-C1 reading brief,
   shadowing cues, 3 vocabulary cards, and 3 MCQ quiz questions in JSON format.
4. Generates fresh British English MP3 files using free edge-tts (no extra API key needed):
   - assets/audio/<slot>.mp3
   - assets/audio/<slot>-vocab-1.mp3 .. <slot>-vocab-3.mp3
   Deletes any old leftover vocab MP3s for that slot and updates data.json.
"""

import asyncio
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

import edge_tts
import feedparser
import requests

TZ_TW = dt.timezone(dt.timedelta(hours=8))
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data.json"
AUDIO_DIR = ROOT / "assets" / "audio"

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

SLOT_CONFIG = {
    "mon-tech": {
        "shortDay": "週一",
        "shortTheme": "科技",
        "windowLabel": "前一週重點",
        "dayTag": "週一 · 科技 · 前一週",
        "cover": "assets/images/mon-tech.jpg",
        "voice": "en-GB-RyanNeural",
        "narratorLabel": "AI 英式主播 · Ryan (男聲)",
        "feeds": [
            ("BBC Technology", "https://feeds.bbci.co.uk/news/technology/rss.xml"),
            ("The Economist Science & Tech", "https://www.economist.com/science-and-technology/rss.xml"),
            ("CNN Technology", "http://rss.cnn.com/rss/edition_technology.rss"),
        ],
    },
    "wed-edu": {
        "shortDay": "週三",
        "shortTheme": "教育",
        "windowLabel": "前一週重點",
        "dayTag": "週三 · 教育 · 前一週",
        "cover": "assets/images/wed-edu.jpg",
        "voice": "en-GB-SoniaNeural",
        "narratorLabel": "AI 英式主播 · Sonia (女聲)",
        "feeds": [
            ("BBC Education", "https://feeds.bbci.co.uk/news/education/rss.xml"),
            ("Times Higher Education", "https://www.timeshighereducation.com/news/rss.xml"),
        ],
    },
    "fri-global": {
        "shortDay": "週五",
        "shortTheme": "國際情勢",
        "windowLabel": "當週重點",
        "dayTag": "週五 · 國際情勢 · 當週",
        "cover": "assets/images/fri-global.jpg",
        "voice": "en-GB-RyanNeural",
        "narratorLabel": "AI 英式主播 · Ryan (男聲)",
        "feeds": [
            ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
            ("CNN World", "http://rss.cnn.com/rss/edition_world.rss"),
            ("The Economist International", "https://www.economist.com/international/rss.xml"),
        ],
    },
}


def detect_slot() -> str:
    forced = os.environ.get("TARGET_SLOT", "").strip()
    if forced in SLOT_CONFIG:
        return forced
    weekday = dt.datetime.now(TZ_TW).weekday()  # Mon=0, Tue=1, Wed=2, Thu=3, Fri=4
    if weekday in (0, 6):
        return "mon-tech"
    if weekday in (2, 1):
        return "wed-edu"
    return "fri-global"


def fetch_latest_article(feeds: list[tuple[str, str]]) -> dict:
    for source_name, url in feeds:
        try:
            resp = requests.get(url, timeout=15, headers={"User-Agent": "MorningBriefBot/1.0"})
            if resp.status_code != 200:
                continue
            parsed = feedparser.parse(resp.content)
            for entry in parsed.entries[:5]:
                title = (entry.get("title") or "").strip()
                link = (entry.get("link") or "").strip()
                summary = re.sub(r"<[^>]+>", "", entry.get("summary") or "").strip()
                if title and link and len(summary) >= 40:
                    pub = entry.get("published") or dt.datetime.now(TZ_TW).strftime("%Y-%m-%d")
                    return {
                        "sourceName": source_name,
                        "title": title,
                        "link": link,
                        "summary": summary[:1200],
                        "published": pub,
                    }
        except Exception as exc:
            print(f"[warn] Feed failed ({source_name}): {exc}", file=sys.stderr)
    raise RuntimeError("No valid RSS article could be fetched from the configured sources.")


def call_gemini(slot: str, cfg: dict, article: dict) -> dict:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY secret is missing. Please add it in GitHub Repo Settings -> Secrets.")

    today_str = dt.datetime.now(TZ_TW).strftime("%Y 年 %m 月 %d 日")
    prompt = f"""
You are an expert English editor creating a concise micro-learning news brief for CEFR B2-C1 learners.
Write strictly based on the source facts below. Do NOT invent statistics or events not implied by the source.

Source: {article['sourceName']}
Original Headline: {article['title']}
Published: {article['published']}
Summary: {article['summary']}
Theme: {cfg['shortDay']} · {cfg['shortTheme']}

Return ONLY a valid JSON object matching this exact schema:
{{
  "title": "Engaging concise English headline (6-11 words)",
  "sourceDateNote": "改寫自 {today_str} {article['sourceName']} 報導（請用一句簡短繁體中文概述主題）",
  "pushPreview": "一段 30 字以內的繁體中文晨間推播預覽文案",
  "paragraphs": [
    [
      {{
        "text": "Clean plain English sentence (no markup).",
        "shadow": "Same sentence with shadowing marks: wrap 1-2 key stressed words/phrases in **UPPERCASE**, add ' / ' for short pauses, and end with ' //'"
      }},
      {{
        "text": "Second sentence in paragraph 1.",
        "shadow": "Second sentence with **STRESS**, ' / ', and ' //'"
      }}
    ],
    [ ... 2 sentences ... ],
    [ ... 2 sentences ... ]
  ],
  "vocab": [
    {{
      "term": "single useful B2-C1 word appearing verbatim in the passage",
      "pos": "noun / verb / adjective / adverb / preposition",
      "ipa": "/IPA/",
      "def": "Concise English-to-English definition.",
      "example": "One natural example sentence using the word."
    }},
    ... exactly 3 items total ...
  ],
  "quiz": [
    {{
      "q": "Multiple-choice reading comprehension question",
      "options": ["Option A", "Option B", "Option C"],
      "answer": 0,
      "rationale": "One short English sentence explaining why the answer is correct."
    }},
    ... exactly 3 items total ...
  ]
}}
""".strip()

    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.4,
            "responseMimeType": "application/json",
        },
    }
    resp = requests.post(endpoint, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


async def synth_mp3(text: str, voice: str, output_path: Path) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate="-4%")
    await communicate.save(str(output_path))


def estimate_duration_sec(full_text: str) -> int:
    words = len(full_text.split())
    return max(40, int(round(words / 2.25)))


def format_mmss(sec: int) -> str:
    m, s = divmod(max(0, sec), 60)
    return f"{m}:{s:02d}"


def cleanup_old_vocab_audio(slot: str, keep_files: set[str]) -> None:
    for old_file in AUDIO_DIR.glob(f"{slot}-vocab-*.mp3"):
        if old_file.name not in keep_files:
            old_file.unlink(missing_ok=True)


async def main() -> None:
    slot = detect_slot()
    cfg = SLOT_CONFIG[slot]
    print(f"[info] Updating slot: {slot} ({cfg['shortDay']} · {cfg['shortTheme']})")

    article = fetch_latest_article(cfg["feeds"])
    print(f"[info] Selected article: {article['sourceName']} — {article['title']}")

    generated = call_gemini(slot, cfg, article)

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate main episode MP3 (overwrites previous file for this slot)
    all_sentences = [
        sent["text"].strip()
        for para in generated["paragraphs"]
        for sent in para
    ]
    full_script = " ".join(all_sentences)
    main_mp3_path = AUDIO_DIR / f"{slot}.mp3"
    await synth_mp3(full_script, cfg["voice"], main_mp3_path)

    duration_sec = estimate_duration_sec(full_script)
    duration_label = format_mmss(duration_sec)

    # 2. Generate 3 vocab MP3s and delete any stale vocab files for this slot
    keep_names = set()
    vocab_items = []
    for idx, item in enumerate(generated["vocab"][:3], start=1):
        fname = f"{slot}-vocab-{idx}.mp3"
        keep_names.add(fname)
        await synth_mp3(f"{item['term']}. {item['example']}", cfg["voice"], AUDIO_DIR / fname)
        vocab_items.append({
            "term": item["term"],
            "audioSrc": f"assets/audio/{fname}",
            "pos": item["pos"],
            "ipa": item["ipa"],
            "def": item["def"],
            "example": item["example"],
        })
    cleanup_old_vocab_audio(slot, keep_names)

    # 3. Update data.json (only replacing this slot's entry)
    episodes = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    new_entry = {
        "id": slot,
        "shortDay": cfg["shortDay"],
        "shortTheme": cfg["shortTheme"],
        "windowLabel": cfg["windowLabel"],
        "dayTag": cfg["dayTag"],
        "durationLabel": duration_label,
        "durationSec": duration_sec,
        "narratorLabel": cfg["narratorLabel"],
        "audioSrc": f"assets/audio/{slot}.mp3",
        "sourceName": article["sourceName"],
        "sourceDateNote": generated["sourceDateNote"],
        "sourceUrl": article["link"],
        "cover": cfg["cover"],
        "title": generated["title"],
        "pushPreview": generated["pushPreview"],
        "paragraphs": generated["paragraphs"],
        "vocab": vocab_items,
        "quiz": generated["quiz"][:3],
    }

    updated = False
    for i, ep in enumerate(episodes):
        if ep.get("id") == slot:
            episodes[i] = new_entry
            updated = True
            break
    if not updated:
        episodes.append(new_entry)

    DATA_PATH.write_text(json.dumps(episodes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[ok] Updated {slot} in data.json and regenerated MP3 assets.")


if __name__ == "__main__":
    asyncio.run(main())
