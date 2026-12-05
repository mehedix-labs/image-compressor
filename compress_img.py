import io
import os
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox
from PIL import Image

SUPPORTED_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
BUILDER_NAME = "Mehedi Hasan"
BUILDER_BRAND = "mehedix-labs"
BUILDER_GITHUB = "https://github.com/mehedix-labs"
BUILDER_EMAIL = "mahdiisgoingon@gmail.com"

BG_MAIN = "#12161F"
BG_CARD = "#1B2230"
BG_INPUT = "#0E121A"
BORDER_COLOR = "#2A3448"
FG_TEXT = "#E6EDF7"
FG_MUTED = "#9AA7BC"
ACCENT_BLUE = "#2B8CEE"
ACCENT_HOVER = "#1E78D4"
BTN_SEC_BG = "#232C3D"
BTN_SEC_HOVER = "#2D384E"

USE_GUIDE_TEXT = """1. Enter Target Size:
   Type a size like 500kb, 1mb, or 250000 (bytes),
   then click OK.

2. Select Input Folder:
   Choose the folder containing the photos you want
   to compress.

3. Select Output Folder:
   Choose where the compressed .jpg photos should
   be saved.

4. Wait for Completion:
   Once all photos are processed, a Complete
   message box will appear."""


def style_button(btn: tk.Button, bg: str, fg: str, hover_bg: str, bd_color: str = None):
    btn.configure(
        bg=bg,
        fg=fg,
        activebackground=hover_bg,
        activeforeground=fg,
        relief="flat",
        bd=0,
        cursor="hand2",
        highlightthickness=1 if bd_color else 0,
        highlightbackground=bd_color if bd_color else bg,
        highlightcolor=ACCENT_BLUE,
    )
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover_bg))
    btn.bind("<Leave>", lambda e: btn.configure(bg=bg))


def parse_size(size_str: str) -> int:
    s = size_str.strip().lower()
    if s.endswith("mb"):
        return int(float(s[:-2]) * 1024 * 1024)
    if s.endswith("kb"):
        return int(float(s[:-2]) * 1024)
    if s.endswith("b"):
        return int(s[:-1])
    return int(s)


def compress_to_target(input_path: str, output_path: str, target_bytes: int):
    img = Image.open(input_path)
    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")

    low, high = 10, 95
    best_data = None

    while low <= high:
        mid = (low + high) // 2
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=mid, optimize=True)
        if buf.tell() <= target_bytes:
            best_data = buf.getvalue()
            low = mid + 1
        else:
            high = mid - 1

    w, h = img.size
    while best_data is None and (w > 200 and h > 200):
        w = int(w * 0.85)
        h = int(h * 0.85)
        resized = img.resize((w, h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        resized.save(buf, format="JPEG", quality=75, optimize=True)
        if buf.tell() <= target_bytes:
            best_data = buf.getvalue()
            break

    if best_data is None:
        buf = io.BytesIO()
        img.resize((max(100, w // 2), max(100, h // 2))).save(
            buf, format="JPEG", quality=40, optimize=True
        )
        best_data = buf.getvalue()

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(best_data)


def ask_target_size(parent: tk.Tk) -> str | None:
    result = {"value": None}

    win = tk.Toplevel(parent)
    win.title("Target Size")
    win.configure(bg=BG_MAIN)
    win.attributes("-topmost", True)
    win.resizable(False, False)

    win.update_idletasks()
    w, h = 430, 156
    x = (win.winfo_screenwidth() // 2) - (w // 2)
    y = (win.winfo_screenheight() // 2) - (h // 2)
    win.geometry(f"{w}x{h}+{x}+{y}")

    tk.Label(
        win,
        text="Target size to compress to (e.g., 500kb, 1mb, 250000):",
        font=("Segoe UI", 10),
        bg=BG_MAIN,
        fg=FG_TEXT,
    ).pack(anchor="w", padx=16, pady=(14, 6))

    entry = tk.Entry(
        win,
        font=("Segoe UI", 10),
        bg=BG_INPUT,
        fg=FG_TEXT,
        insertbackground=FG_TEXT,
        relief="flat",
        highlightthickness=1,
        highlightbackground=BORDER_COLOR,
        highlightcolor=ACCENT_BLUE,
    )
    entry.insert(0, "500kb")
    entry.select_range(0, tk.END)
    entry.focus_set()
    entry.pack(fill="x", padx=16, ipady=4)

    def on_ok(event=None):
        result["value"] = entry.get().strip()
        win.destroy()

    def on_cancel():
        win.destroy()

    def show_guide():
        messagebox.showinfo("How to Use", USE_GUIDE_TEXT, parent=win)

    def show_builder_info():
        info_win = tk.Toplevel(win)
        info_win.title("Builder Information")
        info_win.configure(bg=BG_MAIN)
        info_win.attributes("-topmost", True)
        info_win.resizable(False, False)

        info_win.update_idletasks()
        iw, ih = 370, 215
        ix = (info_win.winfo_screenwidth() // 2) - (iw // 2)
        iy = (info_win.winfo_screenheight() // 2) - (ih // 2)
        info_win.geometry(f"{iw}x{ih}+{ix}+{iy}")

        tk.Label(
            info_win,
            text=f"{BUILDER_BRAND} — {BUILDER_NAME}",
            font=("Segoe UI", 11, "bold"),
            bg=BG_MAIN,
            fg=FG_TEXT,
        ).pack(pady=(18, 10))

        gh_lbl = tk.Label(
            info_win,
            text=f"GitHub: {BUILDER_GITHUB}",
            font=("Segoe UI", 10, "underline"),
            bg=BG_MAIN,
            fg="#4DA3FF",
            cursor="hand2",
        )
        gh_lbl.pack(pady=(0, 6))
        gh_lbl.bind("<Button-1>", lambda e: webbrowser.open_new(BUILDER_GITHUB))

        mail_lbl = tk.Label(
            info_win,
            text=f"Email: {BUILDER_EMAIL}",
            font=("Segoe UI", 10, "underline"),
            bg=BG_MAIN,
            fg="#4DA3FF",
            cursor="hand2",
        )
        mail_lbl.pack(pady=(0, 14))
        mail_lbl.bind("<Button-1>", lambda e: webbrowser.open_new(f"mailto:{BUILDER_EMAIL}"))

        close_btn = tk.Button(info_win, text="Close", width=10, font=("Segoe UI", 9, "bold"), command=info_win.destroy)
        style_button(close_btn, BTN_SEC_BG, FG_TEXT, BTN_SEC_HOVER, BORDER_COLOR)
        close_btn.pack(ipady=3)

        info_win.transient(win)
        info_win.grab_set()
        win.wait_window(info_win)

    btn_row = tk.Frame(win, bg=BG_MAIN)
    btn_row.pack(fill="x", padx=16, pady=(14, 10))

    ok_btn = tk.Button(btn_row, text="OK", width=10, font=("Segoe UI", 9, "bold"), command=on_ok)
    style_button(ok_btn, ACCENT_BLUE, "#FFFFFF", ACCENT_HOVER)
    ok_btn.pack(side="left", ipady=3)

    cancel_btn = tk.Button(btn_row, text="Cancel", width=10, font=("Segoe UI", 9), command=on_cancel)
    style_button(cancel_btn, BTN_SEC_BG, FG_TEXT, BTN_SEC_HOVER, BORDER_COLOR)
    cancel_btn.pack(side="left", padx=(8, 0), ipady=3)

    info_btn = tk.Button(btn_row, text="ℹ", width=3, font=("Segoe UI", 10, "bold"), command=show_builder_info)
    style_button(info_btn, BTN_SEC_BG, FG_TEXT, BTN_SEC_HOVER, BORDER_COLOR)
    info_btn.pack(side="right", ipady=2)

    guide_btn = tk.Button(btn_row, text="Guide", width=6, font=("Segoe UI", 9, "bold"), command=show_guide)
    style_button(guide_btn, BTN_SEC_BG, FG_TEXT, BTN_SEC_HOVER, BORDER_COLOR)
    guide_btn.pack(side="right", padx=(0, 6), ipady=3)

    entry.bind("<Return>", on_ok)
    win.protocol("WM_DELETE_WINDOW", on_cancel)
    win.grab_set()
    parent.wait_window(win)
    return result["value"]


def main():
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    size_input = ask_target_size(root)
    if not size_input:
        root.destroy()
        return

    try:
        target_bytes = parse_size(size_input)
    except ValueError:
        messagebox.showerror("Error", "Invalid size format! Use values like 500kb, 1mb, or 250000.", parent=root)
        root.destroy()
        return

    in_dir = filedialog.askdirectory(title="Select Input Photo Folder", parent=root)
    if not in_dir:
        root.destroy()
        return

    out_dir = filedialog.askdirectory(title="Select Output Folder", parent=root)
    if not out_dir:
        root.destroy()
        return

    files = [
        f for f in os.listdir(in_dir)
        if os.path.isfile(os.path.join(in_dir, f)) and f.lower().endswith(SUPPORTED_EXTS)
    ]
    if not files:
        messagebox.showwarning("Warning", "No supported images found in the selected folder.", parent=root)
        root.destroy()
        return

    os.makedirs(out_dir, exist_ok=True)
    for name in files:
        in_file = os.path.join(in_dir, name)
        base_name = os.path.splitext(name)[0] + ".jpg"
        out_file = os.path.join(out_dir, base_name)
        compress_to_target(in_file, out_file, target_bytes)

    messagebox.showinfo("Complete", f"Done! Compressed {len(files)} image(s).", parent=root)
    root.destroy()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        messagebox.showerror("Error", str(e))