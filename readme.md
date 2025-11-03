
# 🧠 Smart Web Downloader  

**A Modern Multi-threaded URL Extractor & File Downloader built with CustomTkinter*

---

## 🚀 Overview

**Smart Web Downloader** is a Python-based GUI application that allows users to:

- Extract all URLs from any webpage
- Automatically categorize links by file extension or MIME type
- Select specific file types to download
- Download files in bulk to a chosen folder
- View detailed real-time logs — all inside a clean, modern interface built with **CustomTkinter**

It’s designed to be efficient, responsive, and easy to use — even while handling large numbers of URLs, thanks to multi-threading.

---

## ✨ Key Features

✅ **URL Extraction:**  
Extracts all absolute URLs from any given website using regex and BeautifulSoup.

✅ **Automatic Categorization:**  
Groups URLs by file extension (like `.pdf`, `.mp3`, `.jpg`, etc.) or MIME type (like `application/pdf`, `audio/mpeg`, etc.).

✅ **Smart MIME Type Detection:**  
Unclassified URLs can be analyzed by their server response type to detect downloadable files even without extensions.

✅ **Threaded Downloads:**  
Runs extraction, MIME analysis, and downloads in separate threads — keeping the GUI responsive.

✅ **Custom Folder Selection:**  
Easily choose your download folder.

✅ **Activity Log:**  
Detailed live log of every event — including successes, errors, and progress.

✅ **Modern Interface:**  
Built entirely using `CustomTkinter` with adaptive dark/light themes.

---

## 🛠️ Tech Stack

| Component | Description |
|------------|-------------|
| **Python 3.9+** | Core programming language |
| **CustomTkinter** | Modern UI library |
| **Requests** | For network and file handling |
| **BeautifulSoup4** | For parsing HTML and extracting links |
| **Threading** | Keeps the app responsive during heavy tasks |
| **Mimetypes / urllib** | Used for file type detection and safe naming |

---

## 📦 Installation

### 1️⃣ Clone this Repository

```bash
git clone https://github.com/mukkum001/smart-web-downloader.git
cd smart-web-downloader
````

### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

## requirements.txt

```text
customtkinter
requests
beautifulsoup4
```

---

## ▶️ Usage

1. Run the app:

   ```bash
   python smart_web_downloader.py
   ```

2. Enter a website URL (e.g., `https://example.com`)
3. Click **“Extract URLs”**
4. After extraction, click **“Check MIME for Unclassified URLs”** (optional)
5. Select file types (extensions or MIME types)
6. Choose your **Download Folder**
7. Click **“Start Download”**

Your selected files will be downloaded with live progress updates shown in the Activity Log.

---

## 🖥️ Screenshots

**(Add your screenshots here, e.g.)*

| Extract URLs                             | MIME Analysis                          | Downloading                           |
| ---------------------------------------- | -------------------------------------- | ------------------------------------- |
| ![Extract URLs](screenshots/extract.png) | ![MIME Analysis](screenshots/mime.png) | ![Download](screenshots/download.png) |

---

## ⚙️ Folder Structure

```text
smart-web-downloader/
│
├── smart_web_downloader.py    # Main application
├── requirements.txt           # Dependencies
├── README.md                  # Documentation
└── screenshots/               # Optional screenshots
```

---

## 🧩 Notes

- The app skips non-downloadable types like HTML or JSON pages.
- Files are saved with unique names if duplicates exist.
- If a file lacks an extension, the app tries to infer one from its MIME type.
- Uses threading for smooth and responsive operation.

---

🧑‍💻 Author

Mukesh Kumar
💻 GitHub

📧 <mukkum001@gmail.com>

---

## 📜 License

This project is licensed under the **MIT License** — you’re free to use, modify, and distribute it with attribution.

---

## ❤️ Acknowledgements

Special thanks to:

- The **CustomTkinter** community for the beautiful modern UI framework.
- The developers of **Requests** and **BeautifulSoup** for simplifying web automation.

---

> 🧩 *"Smart Web Downloader — Because manual link collection is a thing of the past!"*
