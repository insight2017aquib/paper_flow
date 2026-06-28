# 🚀 PaperFlow: Open Access PDF Downloader

PaperFlow is a powerful, multi-threaded desktop application designed to streamline academic research by automatically fetching, downloading, and cataloging open-access research papers. It provides an intuitive, dark-mode graphical user interface to search for papers via keywords or batch download them using DOIs.

## ✨ Features

- **Multi-Source Keyword Search**: Search across multiple massive databases for research papers:
  - 🧠 **Semantic Scholar** (AI-driven cross-disciplinary search)
  - 🔬 **Europe PMC** (Biology, Life Sciences, Medical)
  - 📐 **arXiv** (Physics, Mathematics, Computer Science)
  - 🎓 **Google Scholar** (Powered by CDP automation to bypass bot detection)
  - 🏥 **PubMed** (Medical research via E-utilities API)
- **Batch DOI Downloader**: Paste a list of DOIs to download their PDFs instantly.
- **Intelligent Fallback System**: If a PDF isn't immediately found via **Unpaywall**, the app automatically tries **Semantic Scholar** and **Europe PMC** as fallback sources.
- **DrissionPage Integration**: Leverages Chrome DevTools Protocol (CDP) for Google Scholar searches, significantly reducing CAPTCHA interruptions. (Includes manual CAPTCHA pausing if triggered).
- **Auto-Save & Excel Export**:
  - Automatically saves all paper metadata (Title, Authors, Year, DOI, URL, Status) to a hidden background database as they download.
  - Instantly export your entire session into a beautifully formatted `.xlsx` file with a single click.
- **Thread-Safe UI**: Built with `CustomTkinter` and thread-safe queues. The UI stays snappy and responsive even when downloading hundreds of PDFs in the background.

## 🏗️ Architecture

The codebase has been refactored into a clean, modular structure:
- `main.py`: Application entry point.
- `ui.py`: Manages the CustomTkinter user interface and thread queues.
- `exporter.py`: Handles background CSV auto-saving and Pandas Excel generation.
- `utils.py`: Common utility functions for string formatting and PDF validation.
- `fetchers/`: Independent modules for each API/Source:
  - `arxiv.py`
  - `europe_pmc.py`
  - `pubmed.py`
  - `scholar.py` (DrissionPage logic)
  - `semantic_scholar.py`
  - `unpaywall.py`

## ⚙️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/insight2017aquib/paper_flow.git
   cd paper_flow
   ```

2. **Install dependencies**:
   Make sure you have Python 3.8+ installed, then run:
   ```bash
   pip install -r requirements.txt
   ```
   *(Main dependencies include `customtkinter`, `requests`, `pandas`, `openpyxl`, and `DrissionPage`)*

3. **Run the App**:
   ```bash
   python main.py
   ```

## 🖥️ Usage

### Search & Fetch Tab
1. Select your preferred database from the dropdown menu (e.g., Semantic Scholar).
2. Enter your keyword (e.g., "Machine Learning in Healthcare").
3. Click "Search & Download". The app will fetch the latest matching open-access papers and download their PDFs straight to your machine.

### Batch Download (DOIs) Tab
1. Paste a list of DOIs (one per line).
2. Click "Start Batch Download". The app will resolve the DOIs via Unpaywall (and fallbacks) and grab the PDFs.

### Exporting Data
After downloading papers from either tab, click the **Export to Excel** button at the bottom of the window to instantly generate a `.xlsx` spreadsheet containing the metadata and links for every paper processed in your session!
