# 📰 NewsHub — RSS News Aggregator CLI

Agregator berita **RSS** berbasis CLI, dibuat dari hasil reverse engineering APK **"World News + Local Newspapers"** (APKPure).

## ✨ Fitur

- 📡 Fetch berita dari **ratusan sumber RSS** (Indonesia & global).
- 🖥️ Tampilan CLI yang rapi & berwarna.
- 🌍 Filter berdasarkan **negara / kategori**.
- ⚡ Cepat & ringan (cuma `feedparser` + `requests`).

## 📦 Instalasi

```bash
git clone https://github.com/sixsevenseven963-cmyk/newshub.git
cd newshub
pip install -r requirements.txt
```

## 🚀 Cara Pakai

```bash
python app.py
python app.py --country ID
```

## 📁 Struktur

```
newshub/
├── app.py
├── feeds.json
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## 📌 Sumber Data

- **APK**: World News + Local Newspapers (APKPure)
- **File**: `default_feeds.json` (hasil decompile)

## ⚠️ Disclaimer

Untuk **edukasi & personal use**.

## 👤 Author

**techhunters-backup**

## 📄 License

MIT License
