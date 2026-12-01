#!/usr/bin/env python3
# ==========================================
# NEWSHUB - Agregator Berita RSS
# by: techhunters-backup
# ==========================================

import json
import os
import sys
import time
import requests
import feedparser
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import trafilatura
    HAS_TRAFILATURA = True
except ImportError:
    HAS_TRAFILATURA = False

# ==== KONFIGURASI ====
WORK_DIR = os.path.dirname(os.path.abspath(__file__))
FEEDS_FILE = os.path.join(WORK_DIR, "feeds.json")
CACHE_TTL = 300
CACHE_FILE = os.path.join(WORK_DIR, ".cache.json")

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# ==== WARNA TERMINAL ====
class C:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

def colored(text, color):
    return f"{color}{text}{C.END}"

# ==== LOAD & CACHE ====
def load_feeds():
    with open(FEEDS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("defaults", [])

def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                cache = json.load(f)
            if time.time() - cache.get("timestamp", 0) < CACHE_TTL:
                return cache.get("entries", [])
        except Exception:
            pass
    return None

def save_cache(entries):
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump({"timestamp": time.time(), "entries": entries}, f, ensure_ascii=False)
    except Exception:
        pass

# ==== FETCH RSS ====
def fetch_feed(feed, limit=10):
    try:
        headers = {"User-Agent": USER_AGENT}
        r = requests.get(feed["url"], headers=headers, timeout=10)
        d = feedparser.parse(r.content)
        entries = []
        for e in d.entries[:limit]:
            entries.append({
                "title": e.get("title", "Tanpa Judul"),
                "link": e.get("link", ""),
                "published": e.get("published", ""),
                "summary": e.get("summary", "")[:150],
                "source": feed["name"],
            })
        return entries
    except Exception:
        return []

def fetch_all(lang_id=None, limit_per_feed=5, use_cache=True):
    if use_cache:
        cached = load_cache()
        if cached:
            print(colored("[✓] Pakai cache (baru aja di-fetch)", C.GREEN))
            return cached

    feeds_data = load_feeds()

    if lang_id:
        feeds_data = [f for f in feeds_data if f["id"] == lang_id]

    tasks = []
    for lang in feeds_data:
        for feed in lang.get("feeds", []):
            tasks.append(feed)

    print(f"\n{colored(f'[*] Fetching {len(tasks)} feeds...', C.CYAN)}\n")

    all_entries = []
    try:
        with ThreadPoolExecutor(max_workers=5) as ex:
            futures = {ex.submit(fetch_feed, f, limit_per_feed): f for f in tasks}
            for i, future in enumerate(as_completed(futures), 1):
                result = future.result()
                all_entries.extend(result)
                source = futures[future]["name"]
                status = colored("✅", C.GREEN) if len(result) > 0 else colored("❌", C.RED)
                print(f"{status} [{i}/{len(tasks)}] {source}: {len(result)} berita")
    except KeyboardInterrupt:
        print(colored("\n[!] Dibatalkan oleh user", C.YELLOW))
        return []

    if all_entries:
        save_cache(all_entries)

    return all_entries

# ==== BACA ARTIKEL ====
def read_article(url):
    if not HAS_TRAFILATURA:
        return "[!] Install dulu: pip install trafilatura"
    try:
        print(colored(f"[*] Mengambil artikel: {url}", C.CYAN))
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return "[!] Gagal download artikel"
        text = trafilatura.extract(downloaded)
        return text if text else "[!] Artikel kosong / ga bisa di-extract"
    except Exception as e:
        return f"[!] Error: {e}"

# ==== EXPORT ====
def export_json(entries, filename="berita_export.json"):
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)
        print(colored(f"✅ Exported: {filename}", C.GREEN))
    except Exception as e:
        print(colored(f"[!] Gagal export: {e}", C.RED))

# ==== TAMPILAN BERITA ====
def show_news(entries, limit=20):
    if not entries:
        print(colored("\n[!] Tidak ada berita.\n", C.YELLOW))
        return

    print("\n" + "=" * 60)
    print(colored(f"       NEWS HUB - {len(entries)} Berita", C.BOLD))
    print("=" * 60)

    for i, e in enumerate(entries[:limit], 1):
        print(f"\n{colored(f'[{i}]', C.YELLOW)} {colored(e['title'], C.BOLD)}")
        print(f"    {colored('Sumber:', C.CYAN)} {e['source']}")
        print(f"    {colored('Link  :', C.CYAN)} {e['link']}")

    print("\n" + "=" * 60)
    print(colored("\nAksi:", C.BOLD))
    print(f"  {colored('[1-{}]', C.YELLOW)} Baca artikel lengkap".format(len(entries[:limit])))
    print(f"  {colored('[e]', C.YELLOW)} Export ke JSON")
    print(f"  {colored('[0]', C.YELLOW)} Skip")

    pilih = input(colored("\nPilih: ", C.BOLD)).strip().lower()

    if pilih == "e":
        export_json(entries[:limit])
    elif pilih.isdigit():
        idx = int(pilih) - 1
        if 0 <= idx < len(entries[:limit]):
            artikel = read_article(entries[idx]["link"])
            print("\n" + "=" * 60)
            print(colored(artikel[:3000], C.END))
            print("\n" + "=" * 60)

# ==== MAIN MENU ====
def main():
    while True:
        print("\n" + "=" * 60)
        print(colored("       NEWSHUB - Agregator Berita", C.BOLD))
        print(colored("           by: techhunters-backup", C.CYAN))
        print("=" * 60)
        print(f"{colored('[1]', C.YELLOW)} Berita Indonesia")
        print(f"{colored('[2]', C.YELLOW)} Berita Internasional (English)")
        print(f"{colored('[3]', C.YELLOW)} Semua Berita")
        print(f"{colored('[4]', C.YELLOW)} Refresh (hapus cache)")
        print(f"{colored('[0]', C.YELLOW)} Keluar")
        print("=" * 60)

        try:
            pilihan = input(colored("Pilih: ", C.BOLD)).strip()
        except KeyboardInterrupt:
            print(colored("\nDadah bro!", C.GREEN))
            break

        if pilihan == "0":
            print(colored("Dadah bro!", C.GREEN))
            break
        elif pilihan == "1":
            entries = fetch_all(lang_id="id", limit_per_feed=5)
            if entries:
                show_news(entries, 20)
        elif pilihan == "2":
            entries = fetch_all(lang_id="en", limit_per_feed=5)
            if entries:
                show_news(entries, 20)
        elif pilihan == "3":
            entries = fetch_all(limit_per_feed=5)
            if entries:
                show_news(entries, 20)
        elif pilihan == "4":
            if os.path.exists(CACHE_FILE):
                os.remove(CACHE_FILE)
            print(colored("[✓] Cache dihapus", C.GREEN))
        else:
            print(colored("[!] Pilihan ga valid", C.RED))

if __name__ == "__main__":
    main()
