import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import re
import os
import threading
import mimetypes

# --- Core Logic Functions (Kept Intact as required) ---

def extract_urls(website_url):
    """Extracts all URLs (absolute links) from a given website."""
    try:
        response = requests.get(website_url, timeout=10)
        response.raise_for_status()
        html = response.text

        urls = set()
        # Regex extraction
        links1 = re.findall(r'https?://[^\s"\'<>]+', html)
        for link1 in links1:
            link1 = link1.strip()
            link1 = re.sub(r'[^\w\-/.]+$', '', link1) # Clean trailing chars
            urls.add(link1)

        soup = BeautifulSoup(html, 'html.parser')
        links2 = soup.find_all('a', href=True)
        
        for link2 in links2:
            _href = link2.get("href")
            absolute_url = urljoin(website_url, _href)  #type:ignore

            if absolute_url and absolute_url not in urls and re.match(r'https?://', absolute_url):
                urls.add(absolute_url)
        return urls
    except requests.RequestException:
        # Returning an empty set on error is safer for the calling function
        return set()

def categorize_urls_by_extension(urls):
    """Categorizes URLs based on their file extensions."""
    categorized = {}
    for url in urls:
        path = urlparse(url).path
        _, ext = os.path.splitext(path)
        ext = ext.lower().lstrip('.')
        if ext:
            categorized.setdefault(ext, []).append(url)
        else:
            categorized.setdefault('other_urls', []).append(url)
    return categorized

# --- CustomTkinter Application ---

class URLDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuration
        self.title("Smart Web Downloader")
        self.geometry("900x650")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # Data stores
        self.categorized_urls = {}
        self.mime_categorized_urls = {}
        self.unclassified_urls = [] # List to hold 'other_urls'
        self.download_folder = os.getcwd() 
        self.extension_checkboxes = []
        self.mime_checkboxes = []

        # Layout setup
        self.grid_columnconfigure(0, weight=35)
        self.grid_columnconfigure(1, weight=65)
        self.grid_rowconfigure(0, weight=1)

        self.left_frame = ctk.CTkFrame(self, width=350, corner_radius=10, fg_color=("gray85", "gray15"))
        self.left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.left_frame.grid_columnconfigure(0, weight=1)

        self.right_frame = ctk.CTkFrame(self, corner_radius=10, fg_color=("gray85", "gray15"))
        self.right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(0, weight=1)

        self._setup_left_panel()
        self._setup_right_panel()

    # --- GUI Setup ---
    
    def _setup_left_panel(self):
        
        # 1. URL Input & Extract Button
        ctk.CTkLabel(self.left_frame, text="Website URL:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        self.url_entry = ctk.CTkEntry(self.left_frame, placeholder_text="Enter URL (e.g., https://example.com)")
        self.url_entry.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="ew")

        self.extract_button = ctk.CTkButton(self.left_frame, text="Extract URLs", command=self._start_url_extraction)
        self.extract_button.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")
        
        # 2. MIME Check Button
        self.mime_button = ctk.CTkButton(self.left_frame, text="Check MIME for Unclassified URLs", command=self._start_mime_check, state="disabled", fg_color="#4beb11")
        self.mime_button.grid(row=3, column=0, padx=15, pady=(0, 15), sticky="ew")
        
        # 3. Scrollable Extension/MIME Area
        ctk.CTkLabel(self.left_frame, text="Select File Types:", font=ctk.CTkFont(weight="bold")).grid(row=4, column=0, padx=15, pady=(5, 5), sticky="w")
        self.scrollable_frame = ctk.CTkScrollableFrame(self.left_frame, label_text="Detected Extensions and MIME Types", label_font=ctk.CTkFont(size=12, weight="bold"))
        self.scrollable_frame.grid(row=5, column=0, padx=15, pady=(0, 15), sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)
        self.left_frame.grid_rowconfigure(5, weight=1)

        # 4. Download Folder
        ctk.CTkLabel(self.left_frame, text="Download Folder:", font=ctk.CTkFont(weight="bold")).grid(row=6, column=0, padx=15, pady=(5, 5), sticky="w")
        self.folder_label = ctk.CTkLabel(self.left_frame, text=self.download_folder, anchor="w", wraplength=600, fg_color=("gray90", "gray20"))
        self.folder_label.grid(row=7, column=0, padx=15, pady=(0, 5), sticky="ew")
        
        self.folder_button = ctk.CTkButton(self.left_frame, text="Choose Folder", command=self._choose_folder)
        self.folder_button.grid(row=8, column=0, padx=15, pady=(0, 10), sticky="ew")

        # 5. Start Download Button
        self.download_button = ctk.CTkButton(self.left_frame, text="Start Download", command=self._start_download, state="disabled", fg_color="green")
        self.download_button.grid(row=9, column=0, padx=15, pady=(10, 15), sticky="ew")

    def _setup_right_panel(self):
        ctk.CTkLabel(self.right_frame, text="Activity Log", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        self.log_textbox = ctk.CTkTextbox(self.right_frame, wrap="word", activate_scrollbars=True, state="disabled")
        self.log_textbox.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        self.reset_button = ctk.CTkButton(self.right_frame, text="Reset App", command=self._reset_app, fg_color="#686868")
        self.reset_button.grid(row=11, column=0, padx=15, pady=(0, 15), sticky="nsew")
        self.right_frame.grid_rowconfigure(1, weight=11)


    # --- Thread-Safe Utility Methods ---

    def _log_status(self, message):
        """Updates the log textbox safely using self.after() on the main thread."""
        self.after(0, self._update_log_textbox, message)

    def _update_log_textbox(self, message):
        """Non-threaded part of logging."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def _choose_folder(self):
        """Opens a dialog to select the download folder."""
        folder = filedialog.askdirectory()
        if folder:
            self.download_folder = folder
            self.folder_label.configure(text=self.download_folder)
            self._log_status(f"Download folder set to: **{folder}**")
        else:
            self._log_status("Download folder selection canceled.")
            
    def _clear_checkboxes(self):
        """Destroys all existing checkboxes in the scrollable frame."""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.extension_checkboxes = []
        self.mime_checkboxes = []

    def _check_download_button(self):
        """Checks if any checkbox is selected and enables/disables the download button."""
        is_selected = any(var.get() for _, var, _ in self.extension_checkboxes) or \
                      any(var.get() for _, var, _ in self.mime_checkboxes)
        
        self.download_button.configure(state="normal" if is_selected else "disabled")

    def _reset_app(self):
        self._clear_checkboxes()
        self.url_entry.delete(0, "end")   # Clear input box
        self.log_textbox.configure(state="normal")
        self.log_textbox.delete("1.0", "end")
        self.extract_button.configure(state='normal', text="Extract URLs")
        self.mime_button.configure(state='normal', text="Check MIME for Unclassified URLs")

    # --- Step 1: URL Extraction (Threaded) ---

    def _start_url_extraction(self):
        """Starts the URL extraction and categorization process in a new thread."""
        url = self.url_entry.get().strip()
        if not re.match(r'https?://', url):
            self._log_status("Error: Please enter a valid URL starting with http:// or https://")
            return

        # Disable controls immediately on the main thread
        self.extract_button.configure(state="disabled", text="Extracting...")
        self.download_button.configure(state="disabled")
        self.mime_button.configure(state="disabled", text="Check MIME for Unclassified URLs")
        self._log_status(f"Starting URL extraction for: {url}")
        
        # Clear previous results
        self._clear_checkboxes()
        self.categorized_urls = {}
        self.mime_categorized_urls = {}
        self.unclassified_urls = []

        # Start thread for extraction
        threading.Thread(target=self._run_extraction_and_categorization, args=(url,), daemon=True).start()

    def _run_extraction_and_categorization(self, url):
        """Threaded function for extraction and initial categorization."""
        urls = extract_urls(url)
        self._log_status(f"Found **{len(urls)}** unique URLs.")
        
        if not urls:
            self.extract_button.configure(state="normal",text= "Extract URLs")    # type: ignore
            self.mime_button.configure(state="disabled",text= f"Check MIME for Unclassified URLs",fg_color= "#00A36C",hover_color="#007E52",text_color= "white")   #type:ignore
            self._log_status("Extraction failed or no URLs found.")
            return
            
        self.categorized_urls = categorize_urls_by_extension(urls)
        
        # Separate 'other_urls' and update MIME button state on the main thread
        if 'other_urls' in self.categorized_urls:
            self.unclassified_urls = self.categorized_urls.pop('other_urls')
            count = len(self.unclassified_urls)
            self.extract_button.configure(text='Done!', state="disabled")
            self.mime_button.configure(state= "normal",text= f"Check MIME for Unclassified URLs ({count})",fg_color="#00A36C",hover_color="#007E52",text_color= "white")
            self._log_status(f"Found **{count}** unclassified URLs. Click the MIME button to analyze them.")
        else:
            self._log_status("All URLs were categorized by extension. No unclassified URLs found.")
            
        # Display existing extension checkboxes
        self.after(0, self._display_checkboxes)

    # --- Step 2: MIME Type Check (Threaded) ---

    def _start_mime_check(self):
        """Starts the MIME type check in a new thread upon button click."""
        if not self.unclassified_urls:
            self._log_status("Error: No unclassified URLs to check.")
            self.mime_button.configure(state="disabled")
            return
            
        # Update button states on the main thread
        self.mime_button.configure(state="disabled", text="Checking MIME...")
        self.extract_button.configure(state="disabled")
        self.download_button.configure(state="disabled")
        
        # Initial log status
        self._log_status(f"Starting MIME type check for **{len(self.unclassified_urls)}** URLs...\nPlease wait until it finish")
        
        # Start the background thread for the long-running task
        threading.Thread(target=self._run_mime_type_check, 
                         args=(self.unclassified_urls,), 
                         daemon=True).start()

    def _run_mime_type_check(self, urls):
        """Threaded function to check and categorize 'other_urls' by MIME type."""
        # MIME types that are NOT considered downloadable
        skip_mime_types = {
            "text/html",
            "text/plain",
            "application/json",
            "application/xml",
            "text/css",
            "text/javascript"
        }
        mime_categories = {}
        total_urls = len(urls)
        
        for idx, url in enumerate(urls):
            # Safe periodic logging to keep the GUI responsive
            if (idx + 1) % 50 == 0 or (idx + 1) == total_urls:
                self._log_status(f"MIME check progress: {idx + 1}/{total_urls} URLs checked.")

            mime_type = self._get_url_mime_type(url)
            if mime_type and (mime_type not in skip_mime_types or not mime_type.startswith("error")):
                mime_categories.setdefault(mime_type, []).append(url)
            else:
                mime_categories.setdefault('unknown_type', []).append(url)

        self.mime_categorized_urls = mime_categories
        self._log_status("MIME type check complete. Updating file types list.")
        
        # Update GUI elements on the main thread
        self.after(0, self._display_checkboxes)
        self.after(0, self.mime_button.configure, {"state": "disabled", "text": "MIME Check Complete"}) # type: ignore
        self.after(0, self.extract_button.configure, {"state": "normal"}) # type: ignore

    def _get_url_mime_type(self, url):
        """Attempts to get MIME type via HEAD request or local guess."""
        try:
            # Try HEAD request (fastest way to get Content-Type)
            response = requests.head(url, timeout=5, allow_redirects=True)
            response.raise_for_status()
            mime = response.headers.get('Content-Type', '').split(';')[0].strip().lower()
            
            # Filter out standard non-downloadable types (like plain HTML)
            if mime and mime not in ['text/html', 'application/octet-stream', 'text/plain']: 
                return mime
            
            # Fallback to mimetypes.guess_type based on URL path
            path = urlparse(url).path
            mime, _ = mimetypes.guess_type(path)
            if mime and mime not in ['text/html', 'application/octet-stream', 'text/plain']:
                return mime
            
            return None 
        except requests.RequestException:
            return None
        except Exception:
            return None

    # --- Step 3: GUI Update and Display ---

    def _display_checkboxes(self):
        """Creates and displays checkboxes for all categorized URL groups."""
        
        # Clear all previous checkboxes to redraw the list cleanly
        self._clear_checkboxes() 
        row_idx = 0
        
        # 1. Display Extension Categories
        if self.categorized_urls:
            ctk.CTkLabel(self.scrollable_frame, text="File Extensions:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=row_idx, column=0, sticky="w", padx=5, pady=5)
            row_idx += 1
            
            for ext, urls in sorted(self.categorized_urls.items()):
                var = tk.BooleanVar(value=False)
                text = f"*.{ext} ({len(urls)})"
                # Link checkbox command to update the download button state
                cb = ctk.CTkCheckBox(self.scrollable_frame, text=text, variable=var, command=self._check_download_button)
                cb.grid(row=row_idx, column=0, sticky="w", padx=10, pady=2)
                self.extension_checkboxes.append((ext, var, urls))
                row_idx += 1

        # 2. Display MIME Type Categories
        if self.mime_categorized_urls:
            ctk.CTkLabel(self.scrollable_frame, text="MIME Types (Unclassified):", font=ctk.CTkFont(size=12, weight="bold")).grid(row=row_idx, column=0, sticky="w", padx=5, pady=5)
            row_idx += 1
            
            for mime, urls in sorted(self.mime_categorized_urls.items()):
                var = tk.BooleanVar(value=False)
                text = f"{mime} ({len(urls)})"
                cb = ctk.CTkCheckBox(self.scrollable_frame, text=text, variable=var, command=self._check_download_button)
                cb.grid(row=row_idx, column=0, sticky="w", padx=10, pady=2)
                self.mime_checkboxes.append((mime, var, urls))
                row_idx += 1
        
        # Ensure download button state is checked after redrawing
        self._check_download_button()
        
    # --- Step 4: Download Logic (Threaded) ---

    def _start_download(self):
        """Initiates the download process in a new thread."""
        selected_urls_map = {}
        total_files = 0

        # Collect selected URLs
        for ext, var, urls in self.extension_checkboxes:
            if var.get():
                selected_urls_map[ext] = urls
                total_files += len(urls)

        for mime, var, urls in self.mime_checkboxes:
            if var.get():
                selected_urls_map[f"MIME:{mime}"] = urls
                total_files += len(urls)

        if total_files == 0:
            self._log_status("Error: No file types selected for download.")
            return

        # Disable controls on the main thread
        self._log_status(f"Starting download of **{total_files}** files to: **{self.download_folder}**")
        self.download_button.configure(state="disabled", text="Downloading...")
        self.extract_button.configure(state="disabled")
        self.mime_button.configure(state="disabled")

        # Start download thread
        threading.Thread(target=self._run_download, args=(selected_urls_map, total_files), daemon=True).start()

    def _run_download(self, selected_urls_map, total_files):
        """Threaded function to handle all file downloads."""
        download_count = 0
        success_count = 0
        
        for category, urls in selected_urls_map.items():
            self._log_status(f"--- Starting download for category: **{category}** ({len(urls)} files) ---")
            
            for url in urls:
                download_count += 1
                try:
                    # Request the file content
                    response = requests.get(url, timeout=15, stream=True)
                    response.raise_for_status()

                    # Determine a safe and unique filename
                    parsed_url = urlparse(url)
                    path = parsed_url.path
                    original_filename = os.path.basename(path) or f"downloaded_file_{download_count}"
                    
                    filename = original_filename
                    filepath = os.path.join(self.download_folder, filename)
                    
                    # Ensure filename is unique
                    counter = 1
                    base, ext = os.path.splitext(filename)
                    while os.path.exists(filepath):
                        filename = f"{base}_{counter}.{ext}"
                        filepath = os.path.join(self.download_folder, filename)
                        counter += 1

                    # Save the file
                    with open(filepath, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                    
                    success_count += 1
                    self._log_status(f"SUCCESS ({success_count}/{total_files}): Saved '{filename}'")

                except requests.RequestException as e:
                    self._log_status(f"ERROR ({download_count}/{total_files}) **{url}**: Request failed - {e}")
                except IOError as e:
                    self._log_status(f"ERROR ({download_count}/{total_files}) **{url}**: File write failed - {e}")
                except Exception as e:
                    self._log_status(f"ERROR ({download_count}/{total_files}) **{url}**: An unknown error occurred - {e}")

        # Final status update
        self._log_status("--- **Download Process Complete** ---")
        self._log_status(f"Total files successfully saved: **{success_count}** / {total_files}")
        
        # Re-enable GUI controls on the main thread
        self.download_button.configure(state= "normal", text= "Start Download") # type: ignore
        self.mime_button.configure(state= "normal") # type: ignore
        # Re-enable MIME button if there are still unclassified URLs
        if self.unclassified_urls:
             self.after(0, self.mime_button.configure, {"state": "normal"}) # type: ignore


if __name__ == "__main__":
    app = URLDownloaderApp()
    app.mainloop()