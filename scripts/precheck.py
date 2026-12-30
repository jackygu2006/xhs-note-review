#!/usr/bin/env python3
"""小红书笔记确定性初筛：字数、标签数、疑似风险词命中。

用法:
    python3 precheck.py note.json
    cat note.json | python3 precheck.py

输入 JSON 字段（都可选）:
    title, body, tags (list 或逗号分隔字符串), cover_text (list 或字符串), images (int)

输出是线索，不是审核结论。命中词必须结合完整语义判断。
"""

import json
import re
import sys
from pathlib import Path

WORDLIST = Path(__file__).with_name("wordlist.json")

CONTACT_PATTERNS = [
    ("手机号", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("微信号/QQ 号", re.compile(r"(?i)(?:wx|vx|v信|微信|qq)\s*[:：]?\s*[a-z0-9_-]{5,}")),
    ("链接", re.compile(r"(?i)https?://|www\.")),
]


def to_text(value):
    if value is None:
        return ""
    if isinstance(value, list):
        return "\n".join(str(v) for v in value)
    return str(value)


def to_tags(value):
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip().lstrip("#") for v in value if str(v).strip()]
    return [t.strip().lstrip("#") for t in re.split(r"[,，\s]+", str(value)) if t.strip()]


def snippet(text, start, end, pad=10):
    left = max(0, start - pad)
    right = min(len(text), end + pad)
    return text[left:right].replace("\n", " ")


def find_words(text, wordlist):
    hits = []
    seen = set()
    for key, cat in wordlist["categories"].items():
        for word in cat["words"]:
            for m in re.finditer(re.escape(word), text):
                item = (cat["label"], word, m.start())
                if item in seen:
                    continue
                seen.add(item)
                hits.append({
                    "category": cat["label"],
                    "word": word,
                    "context": snippet(text, m.start(), m.end()),
                })
    return hits


def count_emoji(text):
    return len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", text))


def main():
    if len(sys.argv) > 1:
        raw = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        raw = sys.stdin.read()
    data = json.loads(raw or "{}")

    title = to_text(data.get("title"))
    body = to_text(data.get("body"))
    tags = to_tags(data.get("tags"))
    cover_text = to_text(data.get("cover_text"))

    paragraphs = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
    longest_paragraph = max((len(p.strip()) for p in paragraphs), default=0)

    result = {
        "counts": {
            "title_chars": len(title.strip()),
            "title_over_20": len(title.strip()) > 20,
            "body_chars": len(body.strip()),
            "paragraphs": len(paragraphs),
            "longest_paragraph_chars": longest_paragraph,
            "tags": len(tags),
            "tags_out_of_range": len(tags) < 5 or len(tags) > 10,
            "emoji": count_emoji(title + body),
            "cover_text_chars": len(cover_text.strip()),
        },
        "word_hits": find_words("\n".join([title, body, cover_text]), json.loads(WORDLIST.read_text(encoding="utf-8"))),
        "contact_hits": [],
    }

    combined = "\n".join([title, body, cover_text])
    for label, pattern in CONTACT_PATTERNS:
        for m in pattern.finditer(combined):
            result["contact_hits"].append({
                "type": label,
                "context": snippet(combined, m.start(), m.end()),
            })

    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("\n提示：以上只是机器线索，不是违规结论。命中词要回到完整语义判断；")
    print("个人体验与效果承诺要分开看。审核结论以 SKILL.md 的三层流程为准。")


if __name__ == "__main__":
    main()
