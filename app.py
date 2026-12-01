#!/usr/bin/env python3
# ==========================================
# NEWSHUB - Agregator Berita RSS
# by: techhunters-backup
# ==========================================

import json
import os
import sys
import time
import feedparser
from concurrent.futures import ThreadPoolExecutor, as_completed

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
FEEDS_FILE = os.path.join(WORK_DIR, "feeds.json")
CACHE_TTL = 300  # 5 menit

def load_feeds():
    with open(FEEDS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("defaults", [])

def fetch_feed(feed, limit=10):
    """Fetch satu RSS feed"""
    try:
        d = feedparser.parse(feed["url"])
        entries = []
        for e in d.entries[:limit]:
            entries.append({
                "title": e.get("title", "Tanpa Judul"),
                "link": e.get("link", ""),
                "published": e.get("published", ""),
                "summary": e.get("summary", "")[:200],
                "source": feed["name"],
            })
        return entries
    except Exception as e:
        return []

def fetch_all(lang_id=None, limit_per_feed=5):
    feeds_data = load_feeds()
    all_entries = []
    
    # Filter by language
    if lang_id:
        feeds_data = [f for f in feeds_data if f["id"] == lang_id]
    
    # Kumpulin semua feed
    tasks = []
    for lang in feeds_data:
        for feed in lang.get("feeds", []):
            tasks.append(feed)
    
    print(f"[*] Fetching {len(tasks)} feeds...")
    
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(fetch_feed, f, limit_per_feed): f for f in tasks}
        for i, future in enumerate(as_completed(futures), 1):
            result = future.result()
            all_entries.extend(result)
            print(f"[{i}/{len(tasks)}] Selesai: {len(result)} berita")
    
    # Urutkan berdasarkan judul (atau bisa by date)
    all_entries.sort(key=lambda x: x["title"])
    return all_entries

def show_news(entries, limit=20):
    print("\n" + "="*60)
    print(f"       NEWS HUB - {len(entries)} Berita")
    print("="*60)
    for i, e in enumerate(entries[:limit], 1):
        print(f"\n[{i}] {e['title']}")
        print(f"    Sumber: {e['source']}")
        print(f"    Link  : {e['link']}")
        print(f"    Ringkas: {e['summary']}...")
    print("\n" + "="*60)

def main():
    while True:
        print("\n" + "="*60)
        print("       NEWSHUB - Agregator Berita")
        print("           by: techhunters-backup")
        print("="*60)
        print("[1] Berita Indonesia")
        print("[2] Berita Internasional (English)")
        print("[3] Semua Berita")
        print("[0] Keluar")
        print("="*60)
        
        pilihan = input("Pilih: ").strip()
        
        if pilihan == "0":
            print("Dadah bro!")
            break
        elif pilihan == "1":
            entries = fetch_all(lang_id="id", limit_per_feed=5)
            show_news(entries, 20)
        elif pilihan == "2":
            entries = fetch_all(lang_id="en", limit_per_feed=5)
            show_news(entries, 20)
        elif pilihan == "3":
            entries = fetch_all(limit_per_feed=3)
            show_news(entries, 30)
        else:
            print("[!] Pilihan tidak valid.")
        
        input("\nTekan Enter...")

if __name__ == "__main__":
    main()
