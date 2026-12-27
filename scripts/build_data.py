#!/usr/bin/env python3
"""由食環署 data.gov.hk 持牌食肆名單（繁體中文 XML）生成 data/restaurants.json。

公開數據，無私人資料、無 token。
用法：
  python3 scripts/build_data.py            # 下載最新 XML 再生成
  python3 scripts/build_data.py --xml 路徑  # 用本機 XML 生成（離線／重現）
"""
import argparse
import collections
import json
import pathlib
import re
import urllib.request
import xml.etree.ElementTree as ET

XML_URL = "https://www.fehd.gov.hk/tc_chi/licensing/license/text/LP_Restaurants_TC.XML"
SOURCE = "食物環境衞生署 data.gov.hk「食肆牌照」數據集（繁體中文 XML）"

# 食環署分區 -> 香港 18 區。油尖（61）同旺角（62）合併做油尖旺區。
# 美食車（31）唔屬於任何一區，標「其他」，原始分區照保留。
DISTRICT_18 = {
    "11": "東區", "12": "灣仔", "15": "南區", "17": "離島", "18": "中西區",
    "31": "其他",
    "51": "觀塘", "52": "九龍城", "53": "黃大仙",
    "61": "油尖旺", "62": "油尖旺", "63": "深水埗",
    "91": "葵青", "92": "荃灣", "93": "屯門", "94": "元朗",
    "95": "大埔", "96": "北區", "97": "沙田", "98": "西貢",
}


def text(el, tag):
    child = el.find(tag)
    return (child.text or "").strip() if child is not None else ""


def codes(root, section):
    el = root.find(section)
    if el is None:
        return {}
    return {c.get("ID"): (c.text or "").strip() for c in el}


def build(xml_bytes):
    root = ET.fromstring(xml_bytes)
    type_labels = codes(root, "TYPE_CODE")
    dist_labels = codes(root, "DIST_CODE")
    info_labels = codes(root, "INFO_CODE")
    restaurants = []
    for lp in root.findall(".//LP"):
        dist_code = text(lp, "DIST")
        info = text(lp, "INFO")
        restaurants.append({
            "name": text(lp, "SS"),
            "address": text(lp, "ADR"),
            "district": DISTRICT_18.get(dist_code, "其他"),
            "district_raw": dist_labels.get(dist_code, dist_code),
            "licence_type": type_labels.get(text(lp, "TYPE"), text(lp, "TYPE")),
            "licence_no": text(lp, "LICNO"),
            "expiry": text(lp, "EXPDATE"),
            "info_codes": re.findall(r"#[A-Z]", info),
        })
    return {
        "source": SOURCE,
        "source_url": XML_URL,
        "generated_date": text(root, "GENERATION_DATE"),
        "count": len(restaurants),
        "district_counts": dict(sorted(collections.Counter(
            r["district"] for r in restaurants).items())),
        "info_code_labels": info_labels,
        "restaurants": restaurants,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", help="本機 XML 路徑；唔俾就下載最新")
    parser.add_argument("--out", help="輸出 JSON 路徑（預設 site/data/restaurants.json）")
    args = parser.parse_args()

    if args.xml:
        xml_bytes = pathlib.Path(args.xml).read_bytes()
    else:
        req = urllib.request.Request(XML_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            xml_bytes = resp.read()

    data = build(xml_bytes)
    out = pathlib.Path(args.out) if args.out else (
        pathlib.Path(__file__).resolve().parent.parent / "data" / "restaurants.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")),
                   encoding="utf-8")
    print(f"生成日期 {data['generated_date']}，記錄 {data['count']} 條 -> {out}")
    print("18區分佈:", data["district_counts"])


if __name__ == "__main__":
    main()
