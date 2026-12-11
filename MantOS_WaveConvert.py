# -*- coding: utf-8 -*-
"""
MantOS WaveConvert
MP3 / Any Audio -> WAV Converter Tool
"""
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass
try:
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("MantOS.WaveConvert.1.0")
except Exception:
    pass

import tkinter as tk
from tkinter import filedialog, ttk
import threading
import queue
import os
import sys
import shutil
import subprocess
import webbrowser

__version__ = "1.0.0"
__company__ = "MantOS"

if getattr(sys, 'frozen', False):
    _APP_DIR = os.path.dirname(sys.executable)
    _RES_DIR = getattr(sys, '_MEIPASS', _APP_DIR)
else:
    _APP_DIR = os.path.dirname(os.path.abspath(__file__))
    _RES_DIR = _APP_DIR

_DEFAULT_OUT_DIR = os.path.join(os.path.expanduser('~'), 'Music', 'MantOS WaveConvert')


def _find_ffmpeg():
    exe_names = ('ffmpeg.exe', 'ffmpeg') if os.name == 'nt' else ('ffmpeg', 'ffmpeg.exe')
    for candidate_dir in (_APP_DIR, _RES_DIR, os.path.dirname(os.path.abspath(__file__))):
        if not candidate_dir:
            continue
        for name in exe_names:
            candidate = os.path.join(candidate_dir, name)
            if os.path.isfile(candidate):
                return candidate
    return shutil.which('ffmpeg')


def _open_folder(path):
    try:
        if hasattr(os, 'startfile'):
            os.startfile(path)
        elif sys.platform == 'darwin':
            subprocess.Popen(['open', path])
        else:
            subprocess.Popen(['xdg-open', path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def _apply_mantos_icon(win):
    try:
        ico_path = ''
        for bd in (_RES_DIR, _APP_DIR, os.path.dirname(os.path.abspath(__file__))):
            if bd:
                cand = os.path.join(bd, 'assets', 'icons', 'my_icon.ico')
                if os.path.isfile(cand):
                    ico_path = cand
                    break
        if not ico_path:
            return
        try:
            if isinstance(win, tk.Tk):
                win.iconbitmap(default=ico_path)
            else:
                win.iconbitmap(ico_path)
        except Exception:
            try:
                win.iconbitmap(ico_path)
            except Exception:
                pass
        try:
            from PIL import Image, ImageTk
            ico = Image.open(ico_path)
            best = ico
            for frame in range(10):
                try:
                    ico.seek(frame)
                    if ico.size[0] > best.size[0]:
                        best = ico.copy()
                except EOFError:
                    break
            p_lg = ImageTk.PhotoImage(best.convert('RGBA').resize((256, 256), Image.LANCZOS))
            p_sm = ImageTk.PhotoImage(best.convert('RGBA').resize((32, 32), Image.LANCZOS))
            win._mantos_icons = (p_lg, p_sm)
            win.wm_iconphoto(isinstance(win, tk.Tk), p_lg, p_sm)
        except Exception:
            pass
    except Exception:
        pass


class AudioConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"MantOS WaveConvert v{__version__}")
        self.root.resizable(True, True)
        self.root.configure(bg='#0B1120')
        _apply_mantos_icon(self.root)

        self._files = []
        self._out_dir = _DEFAULT_OUT_DIR
        self._ffmpeg_path = None
        self._is_converting = False
        self._ui_queue = queue.Queue()
        self._build_ui()
        self.root.update_idletasks()
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        w = max(620, min(root.winfo_reqwidth() + 24, sw - 80))
        h = max(560, min(root.winfo_reqheight() + 20, sh - 80))
        self.root.minsize(540, h)
        root.geometry(f'{w}x{h}+{(sw-w)//2}+{(sh-h)//2}')
        self._check_ffmpeg()

    def _open_help(self):
        hw = tk.Toplevel(self.root)
        _apply_mantos_icon(hw)
        hw.title('How to Use - MantOS WaveConvert')
        hw.configure(bg='#0B1120')
        hw.resizable(True, True)
        hw.columnconfigure(0, weight=1)
        hw.rowconfigure(0, weight=1)
        hw.transient(self.root)

        hcard = tk.Frame(hw, bg='#111C33', highlightbackground='#1E293B', highlightthickness=1, padx=22, pady=18)
        hcard.grid(row=0, column=0, sticky='nsew', padx=16, pady=16)
        hcard.columnconfigure(0, weight=1)
        hcard.rowconfigure(2, weight=1)

        hhdr = tk.Frame(hcard, bg='#111C33')
        hhdr.grid(row=0, column=0, sticky='ew', pady=(0, 12))
        hhdr.columnconfigure(0, weight=1)
        tk.Label(hhdr, text='How to Use - MantOS WaveConvert', font=('Segoe UI', 14, 'bold'), bg='#111C33', fg='#F8FAFC', anchor='w').grid(row=0, column=0, sticky='w')
        tk.Label(hhdr, text='MantOS', font=('Segoe UI', 9, 'bold'), bg='#1E3A8A', fg='#93C5FD', padx=10, pady=3).grid(row=0, column=1, sticky='e')
        tk.Frame(hcard, bg='#1E293B', height=1).grid(row=1, column=0, sticky='ew', pady=(0, 12))

        tframe = tk.Frame(hcard, bg='#0F172A', highlightbackground='#334155', highlightthickness=1)
        tframe.grid(row=2, column=0, sticky='nsew')
        tframe.columnconfigure(0, weight=1)
        tframe.rowconfigure(0, weight=1)
        hsb = tk.Scrollbar(tframe, orient='vertical')
        hsb.grid(row=0, column=1, sticky='ns')
        hbox = tk.Text(tframe, wrap='word', font=('Segoe UI', 10), bg='#0F172A', fg='#E2E8F0',
                       relief='flat', padx=14, pady=12, borderwidth=0, yscrollcommand=hsb.set, height=11, width=54)
        hbox.grid(row=0, column=0, sticky='nsew')
        hsb.config(command=hbox.yview)
        hbox.insert('1.0', (
            "MantOS WaveConvert - How to Use\n\n"
            "1. Check the FFmpeg status bar at the top. FFmpeg must be installed on PATH or placed as ffmpeg.exe next to MantOS - WaveConvert.exe.\n"
            "2. Click Browse Files to select one or more audio files (MP3, OGG, FLAC, AAC, M4A, WMA, WAV).\n"
            "3. Click Change next to Output if you want to save converted WAV files into a custom folder (defaults to Music\\MantOS WaveConvert).\n"
            "4. Click Convert to WAV. All files are processed in the background without extra popups and the output folder opens automatically when finished.\n\n"
            "Requirements:\n"
            "- External tool: FFmpeg (on system PATH or next to the executable)"
        ))
        hbox.config(state='disabled')
        tk.Button(hcard, text='Close', command=hw.destroy, font=('Segoe UI', 10, 'bold'),
                  bg='#2563EB', fg='#FFFFFF', activebackground='#3B82F6', activeforeground='#FFFFFF',
                  relief='flat', padx=20, pady=8, cursor='hand2').grid(row=3, column=0, sticky='ew', pady=(14, 0))

        hw.update_idletasks()
        psw, psh = hw.winfo_screenwidth(), hw.winfo_screenheight()
        rw, rh = max(500, min(hw.winfo_reqwidth() + 20, psw - 80)), max(320, min(hw.winfo_reqheight() + 20, psh - 80))
        hw.minsize(440, 280)
        hw.geometry(f'{rw}x{rh}+{(psw-rw)//2}+{(psh-rh)//2}')

    def _build_ui(self):
        hdr = tk.Frame(self.root, bg='#070D19', height=60)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text='MantOS WaveConvert',
                 font=('Segoe UI', 14, 'bold'), bg='#070D19', fg='#F8FAFC').pack(side=tk.LEFT, padx=20, pady=15)
        tk.Label(hdr, text=f'v{__version__}',
                 font=('Segoe UI', 9, 'bold'), bg='#1E3A8A', fg='#93C5FD', padx=10, pady=3).pack(side=tk.RIGHT, padx=20)

        body = tk.Frame(self.root, bg='#111C33', padx=22, pady=18, highlightbackground='#1E293B', highlightthickness=1)
        body.pack(fill=tk.BOTH, expand=True, padx=18, pady=(14, 8))

        self.lbl_ffmpeg = tk.Label(body, text='Checking FFmpeg...',
                                   font=('Segoe UI', 9), bg='#111C33', fg='#93C5FD')
        self.lbl_ffmpeg.pack(anchor='w', pady=(0, 10))

        drop_frame = tk.Frame(body, bg='#0F172A', highlightbackground='#334155', highlightthickness=1)
        drop_frame.pack(fill=tk.X, pady=(0, 12))

        tk.Label(drop_frame, text='Select audio files to convert to WAV',
                 font=('Segoe UI', 9), bg='#0F172A', fg='#94A3B8').pack(pady=(10, 4))

        btn_select = tk.Button(drop_frame, text='Browse Files',
                               command=self._browse,
                               bg='#2563EB', fg='#FFFFFF',
                               font=('Segoe UI', 9, 'bold'), relief=tk.FLAT,
                               padx=20, pady=7, cursor='hand2')
        btn_select.pack(pady=(0, 10))

        tk.Label(body, text='Selected Files:',
                 font=('Segoe UI', 9, 'bold'), bg='#111C33', fg='#CBD5E1').pack(anchor='w')

        list_frame = tk.Frame(body, bg='#0F172A', highlightbackground='#334155', highlightthickness=1)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(4, 12))

        self.listbox = tk.Listbox(list_frame, height=6, bg='#0F172A', fg='#E2E8F0',
                                  font=('Segoe UI', 9), relief=tk.FLAT,
                                  selectbackground='#2563EB', borderwidth=0,
                                  highlightthickness=0)
        sb = tk.Scrollbar(list_frame, orient='vertical', command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=sb.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        out_row = tk.Frame(body, bg='#111C33')
        out_row.pack(fill=tk.X, pady=(0, 10))
        tk.Label(out_row, text='Output:',
                 font=('Segoe UI', 9, 'bold'), bg='#111C33', fg='#94A3B8', width=7, anchor='w').pack(side=tk.LEFT)
        self.lbl_outdir = tk.Label(out_row, text=self._out_dir,
                                   font=('Segoe UI', 8), bg='#111C33', fg='#E2E8F0',
                                   anchor='w', wraplength=340, justify=tk.LEFT)
        self.lbl_outdir.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.root.bind('<Configure>', lambda e: self.lbl_outdir.config(wraplength=max(220, self.root.winfo_width() - 200)) if e.widget is self.root else None)
        tk.Button(out_row, text='Change', command=self._change_outdir,
                  bg='#1E293B', fg='#E2E8F0', font=('Segoe UI', 8, 'bold'),
                  relief=tk.FLAT, padx=10, pady=4, cursor='hand2').pack(side=tk.RIGHT)

        self.progress = ttk.Progressbar(body, mode='determinate', maximum=100)
        self.progress.pack(fill=tk.X, pady=(0, 8))

        self.lbl_status = tk.Label(body, text='Ready',
                                   font=('Segoe UI', 9), bg='#111C33', fg='#94A3B8')
        self.lbl_status.pack(anchor='w', pady=(0, 10))

        # Action Bar: Convert | Help | Exit
        btn_bar = tk.Frame(body, bg='#111C33')
        btn_bar.pack(fill=tk.X)
        btn_bar.columnconfigure(0, weight=2)
        btn_bar.columnconfigure(1, weight=1)
        btn_bar.columnconfigure(2, weight=1)

        self.btn_convert = tk.Button(btn_bar, text='Convert to WAV',
                                     command=self._start_convert,
                                     bg='#1E293B', fg='#64748B',
                                     disabledforeground='#64748B',
                                     activebackground='#3B82F6', activeforeground='#FFFFFF',
                                     font=('Segoe UI', 10, 'bold'), relief=tk.FLAT,
                                     pady=9, cursor='arrow', state=tk.DISABLED)
        self.btn_convert.grid(row=0, column=0, sticky='ew', padx=(0, 8))
        tk.Button(btn_bar, text='Help', command=self._open_help,
                  bg='#1E3A8A', fg='#E2E8F0', activebackground='#2563EB', activeforeground='#FFFFFF',
                  font=('Segoe UI', 10, 'bold'), relief=tk.FLAT, pady=9, cursor='hand2').grid(row=0, column=1, sticky='ew', padx=(4, 4))
        tk.Button(btn_bar, text='Exit', command=self.root.destroy,
                  bg='#1E293B', fg='#CBD5E1', activebackground='#334155', activeforeground='#FFFFFF',
                  font=('Segoe UI', 10, 'bold'), relief=tk.FLAT, pady=9, cursor='hand2').grid(row=0, column=2, sticky='ew', padx=(8, 0))

        ftr = tk.Frame(self.root, bg='#0B1120')
        ftr.pack(fill=tk.X, padx=18, pady=(0, 10))
        l_ftr = tk.Label(ftr, text='© 2026 | A product by MantOS', font=('Segoe UI', 9), bg='#0B1120', fg='#60A5FA', cursor='hand2')
        l_ftr.pack(side=tk.LEFT)
        l_ftr.bind('<Button-1>', lambda e: webbrowser.open('https://mantos.in/'))
        r_ftr = tk.Label(ftr, text='Developed By - Mantra Riziya', font=('Segoe UI', 9, 'bold'), bg='#0B1120', fg='#94A3B8', cursor='hand2')
        r_ftr.pack(side=tk.RIGHT)
        r_ftr.bind('<Button-1>', lambda e: webbrowser.open('https://github.com/mantrariziya'))

    def _set_convert_enabled(self, enabled):
        if enabled:
            self.btn_convert.config(state=tk.NORMAL, bg='#2563EB', fg='#FFFFFF', cursor='hand2')
        else:
            self.btn_convert.config(state=tk.DISABLED, bg='#1E293B', fg='#64748B', cursor='arrow')

    def _drain_ui_queue(self):
        while True:
            try:
                cb = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            try:
                cb()
            except tk.TclError:
                pass

    def _poll_ui_queue(self):
        self._drain_ui_queue()
        if self._is_converting:
            self.root.after(50, self._poll_ui_queue)

    def _check_ffmpeg(self):
        ffmpeg_bin = _find_ffmpeg()
        if ffmpeg_bin:
            self._ffmpeg_path = ffmpeg_bin
            self.lbl_ffmpeg.config(text='[OK] FFmpeg found - Ready to convert', fg='#34D399')
            self._set_convert_enabled(True)
        else:
            self._ffmpeg_path = None
            self.lbl_ffmpeg.config(text='[!] FFmpeg not found - Place ffmpeg.exe next to this app', fg='#FBBF24')
            self._set_convert_enabled(False)

    def _browse(self):
        files = filedialog.askopenfilenames(
            title='Select Audio Files',
            filetypes=[('Audio Files', '*.mp3 *.ogg *.flac *.aac *.m4a *.wma *.wav'), ('All Files', '*.*')]
        )
        if files:
            self._files = list(files)
            self.listbox.delete(0, tk.END)
            for f in self._files:
                self.listbox.insert(tk.END, os.path.basename(f))
            self.progress.config(value=0)
            self.lbl_status.config(text=f'{len(self._files)} file(s) selected', fg='#CBD5E1')

    def _change_outdir(self):
        d = filedialog.askdirectory(title='Select Output Folder', initialdir=self._out_dir if os.path.isdir(self._out_dir) else os.path.expanduser('~'))
        if d:
            self._out_dir = d
            self.lbl_outdir.config(text=d)

    def _start_convert(self):
        if self._is_converting:
            return
        if not self._files:
            self.lbl_status.config(text='No files selected!', fg='#F87171')
            return
        if not self._ffmpeg_path:
            self.lbl_status.config(text='FFmpeg is required to convert audio files!', fg='#F87171')
            return
        self._is_converting = True
        self._set_convert_enabled(False)
        self.progress.config(value=0)
        files_snapshot = list(self._files)
        out_dir = self._out_dir
        ffmpeg_bin = self._ffmpeg_path
        self.root.after(50, self._poll_ui_queue)
        threading.Thread(target=self._convert, args=(files_snapshot, out_dir, ffmpeg_bin), daemon=True).start()

    def _convert(self, files, out_dir, ffmpeg_bin):
        total = len(files)
        done = 0
        errors = []
        used_names = set()
        run_kwargs = {'capture_output': True, 'text': True, 'encoding': 'utf-8', 'errors': 'replace'}
        if os.name == 'nt':
            run_kwargs['creationflags'] = getattr(subprocess, 'CREATE_NO_WINDOW', 0x08000000)

        try:
            os.makedirs(out_dir, exist_ok=True)
            for idx, fpath in enumerate(files, start=1):
                stem = os.path.splitext(os.path.basename(fpath))[0] or 'audio'
                candidate_name = stem
                suffix = 2
                while candidate_name.lower() in used_names:
                    candidate_name = f'{stem}_{suffix}'
                    suffix += 1
                used_names.add(candidate_name.lower())
                out_path = os.path.join(out_dir, candidate_name + '.wav')

                self._ui_queue.put(lambda n=os.path.basename(fpath), i=idx, t=total: self.lbl_status.config(
                    text=f'Converting ({i}/{t}): {n}...', fg='#60A5FA'))
                try:
                    cmd = [ffmpeg_bin, '-y', '-i', fpath, '-vn', '-acodec', 'pcm_s16le', out_path]
                    res = subprocess.run(cmd, **run_kwargs)
                    if res.returncode == 0 and os.path.isfile(out_path):
                        done += 1
                    else:
                        detail = (res.stderr or res.stdout or f'exit code {res.returncode}').strip().splitlines()
                        err_line = detail[-1] if detail else f'exit code {res.returncode}'
                        errors.append(f'{os.path.basename(fpath)}: {err_line}')
                except Exception as e:
                    errors.append(f'{os.path.basename(fpath)}: {e}')

                pct = int((idx / total) * 100)
                self._ui_queue.put(lambda p=pct: self.progress.config(value=p))

            if errors:
                msg = f'{done}/{total} converted. Errors:\n' + '\n'.join(errors[:4])
                if len(errors) > 4:
                    msg += f'\n...and {len(errors) - 4} more'
                self._ui_queue.put(lambda m=msg: self.lbl_status.config(text=m, fg='#F87171'))
            else:
                self._ui_queue.put(lambda d=done, o=out_dir: self.lbl_status.config(
                    text=f'[OK] {d} file(s) converted -> {o}', fg='#34D399'))
                self._ui_queue.put(lambda o=out_dir: _open_folder(o))
        except Exception as e:
            self._ui_queue.put(lambda err=str(e): self.lbl_status.config(text=f'Output error: {err}', fg='#F87171'))
        finally:
            def _finish():
                self._is_converting = False
                self._set_convert_enabled(bool(self._ffmpeg_path))
            self._ui_queue.put(_finish)


if __name__ == '__main__':
    root = tk.Tk()
    app = AudioConverterApp(root)
    root.mainloop()
