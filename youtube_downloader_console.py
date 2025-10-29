import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from yt_dlp import YoutubeDL

# Ensure ffmpeg binaries are discoverable. User-specified path: C:\ffmpeg\bin
# We prepend this to PATH so yt-dlp (and any subprocess) can find ffmpeg/ffprobe.
FFMPEG_DIR = r"C:\ffmpeg\bin"
if os.path.isdir(FFMPEG_DIR):
    os.environ["PATH"] = FFMPEG_DIR + os.pathsep + os.environ.get("PATH", "")

# ตั้งธีมและโหมดสี
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class YouTubeDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🎬 YouTube Downloader (Modern GUI)")
        self.geometry("650x520")
        self.resizable(False, False)

        self.url_var = tk.StringVar()
        self.format_var = tk.StringVar(value="mp4")
        self.quality_var = tk.StringVar(value="best")
        self.output_dir = tk.StringVar(value=os.getcwd())

        self.create_widgets()

    def create_widgets(self):
        header = ctk.CTkLabel(self, text="🎥 YouTube Video Downloader", font=("Arial", 24, "bold"))
        header.pack(pady=20)
        desc = ctk.CTkLabel(self, text="ดาวน์โหลดวิดีโอหรือเสียงจาก YouTube ได้ง่าย ๆ", font=("Arial", 14))
        desc.pack()

        # URL input
        url_frame = ctk.CTkFrame(self)
        url_frame.pack(pady=15, padx=20, fill="x")
        ctk.CTkLabel(url_frame, text="🔗 วางลิงก์ YouTube:").pack(anchor="w", padx=10, pady=5)
        entry_frame = ctk.CTkFrame(url_frame)
        entry_frame.pack(fill="x", padx=10, pady=5)
        self.url_entry = ctk.CTkEntry(entry_frame, textvariable=self.url_var,
                                      placeholder_text="https://www.youtube.com/watch?v=...")
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.url_entry.bind("<Control-v>", self.paste_clipboard)
        paste_button = ctk.CTkButton(entry_frame, text="📋 วางลิงก์", width=80, command=self.paste_clipboard)
        paste_button.pack(side="right")

        # Format + Quality
        options_frame = ctk.CTkFrame(self)
        options_frame.pack(pady=10)
        ctk.CTkLabel(options_frame, text="รูปแบบไฟล์:").grid(row=0, column=0, padx=10, pady=5)
        self.format_box = ctk.CTkComboBox(options_frame, values=["mp4", "mp3"], variable=self.format_var, width=120)
        self.format_box.grid(row=0, column=1, padx=10, pady=5)
        ctk.CTkLabel(options_frame, text="คุณภาพวิดีโอ:").grid(row=0, column=2, padx=10, pady=5)
        self.quality_box = ctk.CTkComboBox(options_frame, values=["best", "1080", "720", "480", "360"],
                                           variable=self.quality_var, width=120)
        self.quality_box.grid(row=0, column=3, padx=10, pady=5)

        # Folder selection
        folder_frame = ctk.CTkFrame(self)
        folder_frame.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(folder_frame, text="📁 โฟลเดอร์บันทึก:").pack(anchor="w", padx=10, pady=5)
        ctk.CTkButton(folder_frame, text="เลือกโฟลเดอร์...", command=self.select_folder, fg_color="#3B82F6").pack(pady=5)
        self.folder_label = ctk.CTkLabel(folder_frame, textvariable=self.output_dir, text_color="#9CA3AF")
        self.folder_label.pack()

        # Download button
        ctk.CTkButton(self, text="⬇️ ดาวน์โหลด", fg_color="#10B981", text_color="white",
                      font=("Arial", 16, "bold"), width=200, height=40, command=self.start_download).pack(pady=20)

        # Progress info
        self.progress = ctk.CTkProgressBar(self, width=400)
        self.progress.pack(pady=10)
        self.progress.set(0)
        self.progress_label = ctk.CTkLabel(self, text="", font=("Arial", 12))
        self.progress_label.pack()

    def paste_clipboard(self, event=None):
        try:
            text = self.clipboard_get()
            self.url_var.set(text)
        except tk.TclError:
            messagebox.showwarning("Clipboard ว่าง", "ไม่มีข้อความในคลิปบอร์ด")

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir.set(folder)

    def start_download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("แจ้งเตือน", "กรุณาวางลิงก์ YouTube ก่อน")
            return
        threading.Thread(target=self.download_video, daemon=True).start()

    def download_video(self):
        url = self.url_var.get()
        fmt = self.format_var.get()
        quality = self.quality_var.get()
        out_dir = self.output_dir.get()

        self.progress_label.configure(text="เริ่มดาวน์โหลด...")
        self.progress.set(0)

        ydl_opts = {
            'outtmpl': os.path.join(out_dir, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
            'progress_hooks': [self.hook],
            # Tell yt-dlp where ffmpeg binaries are located (in case PATH isn't picked up)
            'ffmpeg_location': FFMPEG_DIR,
    }

        if fmt == "mp3":
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            if quality == "best":
                ydl_opts['format'] = 'bestvideo+bestaudio/best'
            else:
                ydl_opts['format'] = f"bestvideo[height<={quality}]+bestaudio/best"

        try:
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            self.progress_label.configure(text="✅ ดาวน์โหลดเสร็จสิ้น!")
            messagebox.showinfo("สำเร็จ", "ดาวน์โหลดสำเร็จ!")
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาด:\n{e}")

    def hook(self, d):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 1
            downloaded = d.get('downloaded_bytes', 0)
            percent = downloaded / total
            self.progress.set(percent)
            self.progress_label.configure(text=f"กำลังดาวน์โหลด... {percent*100:.1f}%")
            self.update()
        elif d['status'] == 'finished':
            self.progress_label.configure(text="กำลังแปลงไฟล์...")

if __name__ == "__main__":
    app = YouTubeDownloaderApp()
    app.mainloop()
