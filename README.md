# 🗜️ HuffPress — Huffman File Compressor

A modern web-based file compression tool powered by the **Huffman Coding** algorithm. Lossless, fast, and beautifully designed.

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- **Lossless Compression** — Original data perfectly reconstructed every time
- **Huffman Coding** — Efficient variable-length encoding based on character frequency
- **Modern UI** — Dark, editorial design with smooth animations and drag-and-drop
- **Real-Time Stats** — Original size, compressed size, and compression ratio displayed after each operation
- **14+ File Types** — TXT, CSV, JSON, XML, Markdown, Python, JS, HTML, CSS, Java, C/C++, YAML, INI
- **Privacy First** — Files deleted immediately after processing, no permanent storage

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

## 📁 Project Structure

```
huffman_compressor/
├── app.py              # Flask routes & API
├── huffman.py          # Huffman coding algorithm
├── requirements.txt
├── README.md
└── templates/
    ├── home.html       # Landing page
    ├── compress.html   # Compression UI
    └── decompress.html # Decompression UI
```

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home page |
| GET | `/compress` | Compression UI |
| POST | `/api/compress` | Upload & compress file → returns `.huff` |
| GET | `/decompress` | Decompression UI |
| POST | `/api/decompress` | Upload `.huff` → returns original `.txt` |

### Response Headers (compress)
- `X-Original-Size` — original bytes
- `X-Compressed-Size` — compressed bytes
- `X-Compression-Ratio` — percentage saved
- `X-Original-Size-Human` — human-readable original size
- `X-Compressed-Size-Human` — human-readable compressed size

## 📊 Typical Compression Ratios

| File Type | Compression |
|-----------|-------------|
| Plain Text | 40–60% |
| Source Code | 50–70% |
| JSON / XML | 60–80% |
| Log Files | 50–70% |

## 🛠️ Algorithm

Huffman coding assigns shorter binary codes to frequent characters and longer codes to rare ones:

1. Count character frequencies
2. Build a min-heap priority queue
3. Construct binary tree bottom-up
4. Assign codes by tree path (left=0, right=1)
5. Encode text → pack to bytes → save with decode table

**Time complexity:** O(n log n) | **Space:** O(n)

## 👨‍💻 Author

**Aashish** · [@Rakesh95686](https://github.com/Rakesh95686) · rakeshlohani47@gmail.com

---

Made with ❤️ and Python
