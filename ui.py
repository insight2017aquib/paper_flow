import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import queue
import time
import os
from pathlib import Path

from fetchers.unpaywall import extract_doi, get_unpaywall_data, get_pdf_url, download_pdf
from fetchers.pubmed import search_pubmed
from fetchers.scholar import setup_browser, search_scholar
from fetchers.arxiv import search_arxiv
from fetchers.semantic_scholar import search_semantic_scholar, get_semantic_scholar_pdf_by_doi
from fetchers.europe_pmc import search_europe_pmc, get_europe_pmc_pdf_by_doi
from utils import sanitize_filename, is_valid_pdf
from exporter import init_autosave, append_result, export_to_excel

class PaperFlowApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("PaperFlow - Open Access Downloader")
        self.geometry("900x700")
        ctk.set_appearance_mode("dark")
        
        # Configuration
        self.output_dir = Path.home() / "Downloads" / "PaperFlow_Papers"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.autosave_path = init_autosave(self.output_dir)
        self.browser_path = "" # Optional custom Chrome path
        self.email = "example@example.com"
        
        # Threading Queue
        self.msg_queue = queue.Queue()
        
        self.create_ui()
        self.check_queue()
        
    def create_ui(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.tab_search = self.tabview.add("Search & Fetch")
        self.tab_batch = self.tabview.add("Batch Download (DOIs)")
        self.tab_settings = self.tabview.add("Settings")
        
        self.build_search_tab()
        self.build_batch_tab()
        self.build_settings_tab()
        
        # Global Log & Controls
        control_frame = ctk.CTkFrame(self)
        control_frame.pack(padx=20, pady=5, fill="x")
        
        self.progress = ctk.CTkProgressBar(control_frame)
        self.progress.pack(side="left", padx=10, fill="x", expand=True)
        self.progress.set(0)
        
        self.export_btn = ctk.CTkButton(control_frame, text="Export to Excel", command=self.do_export)
        self.export_btn.pack(side="right", padx=10)
        
        self.log_box = ctk.CTkTextbox(self, height=150, state="disabled")
        self.log_box.pack(padx=20, pady=10, fill="x")
        
    def build_search_tab(self):
        frame = ctk.CTkFrame(self.tab_search)
        frame.pack(pady=20, padx=20, fill="x")
        
        ctk.CTkLabel(frame, text="Keyword Search:").pack(side="left", padx=10)
        self.search_entry = ctk.CTkEntry(frame, width=300)
        self.search_entry.pack(side="left", padx=10)
        
        self.source_var = ctk.StringVar(value="PubMed")
        source_menu = ctk.CTkOptionMenu(frame, values=["PubMed", "Google Scholar", "arXiv", "Semantic Scholar", "Europe PMC"], variable=self.source_var)
        source_menu.pack(side="left", padx=10)
        
        self.search_btn = ctk.CTkButton(frame, text="Search & Download", command=self.start_search)
        self.search_btn.pack(side="left", padx=10)
        
    def build_batch_tab(self):
        ctk.CTkLabel(self.tab_batch, text="Paste DOIs (one per line):").pack(anchor="w", padx=20, pady=5)
        self.doi_textbox = ctk.CTkTextbox(self.tab_batch, height=150)
        self.doi_textbox.pack(padx=20, fill="both", expand=True)
        
        btn_frame = ctk.CTkFrame(self.tab_batch)
        btn_frame.pack(pady=10)
        
        self.batch_btn = ctk.CTkButton(btn_frame, text="Start Batch Download", command=self.start_batch)
        self.batch_btn.pack(side="left", padx=10)
        
    def build_settings_tab(self):
        # Email
        f1 = ctk.CTkFrame(self.tab_settings)
        f1.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(f1, text="Email (for Unpaywall):").pack(side="left", padx=10)
        self.email_entry = ctk.CTkEntry(f1, width=250)
        self.email_entry.pack(side="left", padx=10)
        self.email_entry.insert(0, self.email)
        
        # Save Folder
        f2 = ctk.CTkFrame(self.tab_settings)
        f2.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(f2, text="Save Folder:").pack(side="left", padx=10)
        self.folder_lbl = ctk.CTkLabel(f2, text=str(self.output_dir), text_color="lightblue")
        self.folder_lbl.pack(side="left", padx=10)
        ctk.CTkButton(f2, text="Change", command=self.change_folder).pack(side="right", padx=10)
        
        # Browser Path
        f3 = ctk.CTkFrame(self.tab_settings)
        f3.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(f3, text="Chrome Path (Optional):").pack(side="left", padx=10)
        self.browser_entry = ctk.CTkEntry(f3, width=250, placeholder_text="Auto-detect")
        self.browser_entry.pack(side="left", padx=10)
        
    def change_folder(self):
        new_path = filedialog.askdirectory()
        if new_path:
            self.output_dir = Path(new_path)
            self.folder_lbl.configure(text=str(self.output_dir))
            self.autosave_path = init_autosave(self.output_dir)
            
    def log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        
    def check_queue(self):
        """Poll the message queue for updates from background threads."""
        try:
            while True:
                msg = self.msg_queue.get_nowait()
                if msg["type"] == "log":
                    self.log(msg["msg"])
                elif msg["type"] == "progress":
                    self.progress.set(msg["val"])
                elif msg["type"] == "done":
                    self.search_btn.configure(state="normal")
                    self.batch_btn.configure(state="normal")
                    messagebox.showinfo("Finished", "Task completed!")
        except queue.Empty:
            pass
        finally:
            self.after(100, self.check_queue)
            
    def do_export(self):
        ok, msg = export_to_excel(self.autosave_path, self.output_dir)
        if ok:
            messagebox.showinfo("Export Success", f"Saved to:\n{msg}")
        else:
            messagebox.showerror("Export Failed", msg)

    def start_search(self):
        query = self.search_entry.get().strip()
        source = self.source_var.get()
        self.email = self.email_entry.get().strip()
        self.browser_path = self.browser_entry.get().strip()
        
        if not query:
            messagebox.showwarning("Warning", "Please enter a keyword.")
            return
            
        self.search_btn.configure(state="disabled")
        self.batch_btn.configure(state="disabled")
        self.progress.set(0)
        self.log(f"Starting {source} search for: {query}")
        
        threading.Thread(target=self.run_search_thread, args=(query, source), daemon=True).start()

    def run_search_thread(self, query, source):
        try:
            if source == "PubMed":
                papers = search_pubmed(query, max_results=10)
            elif source == "Google Scholar":
                self.msg_queue.put({"type": "log", "msg": "Starting Chrome browser..."})
                page = setup_browser(self.browser_path if self.browser_path else None)
                papers = search_scholar(query, page, self.msg_queue, max_results=10)
                page.quit()
            elif source == "arXiv":
                papers = search_arxiv(query, max_results=10)
            elif source == "Semantic Scholar":
                papers = search_semantic_scholar(query, max_results=10)
            elif source == "Europe PMC":
                papers = search_europe_pmc(query, max_results=10)
            else:
                papers = []
                
            total = len(papers)
            self.msg_queue.put({"type": "log", "msg": f"Found {total} papers. Starting downloads..."})
            
            for i, paper in enumerate(papers, 1):
                self.msg_queue.put({"type": "progress", "val": i / total})
                self.process_paper_download(paper, i, total)
                
        except Exception as e:
            self.msg_queue.put({"type": "log", "msg": f"Error in thread: {e}"})
        finally:
            self.msg_queue.put({"type": "done"})

    def start_batch(self):
        lines = [l.strip() for l in self.doi_textbox.get("1.0", "end").splitlines() if l.strip()]
        self.email = self.email_entry.get().strip()
        
        if not lines:
            messagebox.showwarning("Warning", "Please enter DOIs.")
            return
            
        self.search_btn.configure(state="disabled")
        self.batch_btn.configure(state="disabled")
        self.progress.set(0)
        
        threading.Thread(target=self.run_batch_thread, args=(lines,), daemon=True).start()
        
    def run_batch_thread(self, lines):
        try:
            total = len(lines)
            for i, line in enumerate(lines, 1):
                self.msg_queue.put({"type": "progress", "val": i / total})
                doi = extract_doi(line)
                if not doi:
                    self.msg_queue.put({"type": "log", "msg": f"[{i}/{total}] Invalid DOI: {line}"})
                    continue
                    
                paper = {"doi": doi, "title": "Unknown", "source": "Batch"}
                self.process_paper_download(paper, i, total)
        finally:
            self.msg_queue.put({"type": "done"})

    def process_paper_download(self, paper, idx, total):
        """Handle Unpaywall lookup and downloading."""
        doi = paper.get("doi")
        pdf_url = paper.get("pdf_url")
        filename_base = paper.get("title", f"Paper_{idx}")
        if paper.get("first_author") and paper.get("year"):
            filename_base = f"{paper['first_author']}_{paper['year']}_{filename_base}"
            
        filename = sanitize_filename(filename_base) + ".pdf"
        save_path = self.output_dir / filename
        
        # Avoid duplicate downloads
        if save_path.exists() and is_valid_pdf(save_path):
            self.msg_queue.put({"type": "log", "msg": f"[{idx}/{total}] Already exists: {filename}"})
            append_result(self.autosave_path, paper, "Already Existed")
            return
            
        # Try finding PDF if not provided
        if not pdf_url and doi:
            # 1. Unpaywall
            upw_data = get_unpaywall_data(doi, self.email)
            if upw_data:
                pdf_url = get_pdf_url(upw_data)
                
            # 2. Semantic Scholar Fallback
            if not pdf_url:
                pdf_url = get_semantic_scholar_pdf_by_doi(doi)
                
            # 3. Europe PMC Fallback
            if not pdf_url:
                pdf_url = get_europe_pmc_pdf_by_doi(doi)
                
        if pdf_url:
            if download_pdf(pdf_url, save_path) and is_valid_pdf(save_path):
                self.msg_queue.put({"type": "log", "msg": f"[{idx}/{total}] Downloaded: {filename}"})
                append_result(self.autosave_path, paper, "Success")
            else:
                self.msg_queue.put({"type": "log", "msg": f"[{idx}/{total}] Failed to download valid PDF"})
                if save_path.exists():
                    save_path.unlink()
                append_result(self.autosave_path, paper, "Failed Download")
        else:
            self.msg_queue.put({"type": "log", "msg": f"[{idx}/{total}] No Open Access PDF found"})
            append_result(self.autosave_path, paper, "No OA PDF")
            
        time.sleep(0.5)
