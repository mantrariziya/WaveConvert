# MantOS WaveConvert

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/Tkinter-GUI-2563EB?style=for-the-badge&logo=python&logoColor=white)](https://docs.python.org/3/library/tkinter.html)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-Audio_Engine-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Pillow](https://img.shields.io/badge/Pillow-Icon_Support-059669?style=for-the-badge&logo=python&logoColor=white)](https://python-pillow.org/)

A responsive dark-themed desktop utility built with Python, Tkinter, and direct FFmpeg CLI execution to batch-convert MP3, OGG, FLAC, AAC, M4A, WMA, and WAV audio files into standard 16-bit PCM WAV without Python 3.13 `pydub` or `audioop` issues.

![MantOS WaveConvert Preview](screenshots/preview.png)

---

## Why This Project?

Quickly batch-converting multiple compressed audio tracks into uncompressed WAV typically requires memorizing FFmpeg CLI flags or relying on Python wrappers like `pydub` that break on Python 3.13 (`audioop` removal).

* Calls `ffmpeg` directly via `subprocess` with hidden Windows console flags (`CREATE_NO_WINDOW`), preventing window flicker during batch runs.
* Saves output WAV files into a user-writable `~/Music/MantOS WaveConvert` folder (or any custom folder) with automatic batch duplicate filename handling.

---

## Features

| Feature | Description | Status |
|---|---|---|
| Direct FFmpeg CLI Pipeline | Converts MP3, OGG, FLAC, AAC, M4A, WMA, and WAV to 16-bit PCM WAV (`pcm_s16le`) without `pydub`. | Complete |
| Thread-Safe Progress Queue | Streams live conversion progress (`queue.Queue`) safely to the Tkinter main loop with no UI freezes. | Complete |
| Writable Output & Auto-Open | Defaults to `~/Music/MantOS WaveConvert`, resolves filename collisions cleanly, and opens the output folder on completion. | Complete |
| Responsive Dark Slate UI | High-DPI window with FFmpeg availability check, custom titlebar/taskbar icon, and built-in Help dialog. | Complete |

---

## Tech Stack & Dependencies

| Layer | Technology | Purpose |
|---|---|---|
| Core GUI | Python `tkinter` & `ttk` | Dark Slate layout, multi-file picker, progress bar, and Help window |
| Audio Conversion | `ffmpeg` (`subprocess`) | Direct `pcm_s16le` WAV transcoding with `CREATE_NO_WINDOW` on Windows |
| Concurrency | `threading` & `queue.Queue` | Background batch conversion with thread-safe Tkinter UI polling |
| App Icon | `Pillow` (`Image`, `ImageTk`) | High-DPI window and taskbar icon rendering (optional fallback to `.ico`) |

---

## Project Structure

```text
MantOS WaveConvert/
├── MantOS_WaveConvert.py                  # Application source & entry point
├── LICENSE                                # MIT License
├── README.md                             
├── .gitignore                            
├── assets/
│   └── icons/
│       └── my_icon.ico
├── docs/
│   ├── HOW_TO_USE.txt
│   └── LICENSE.txt
├── MantOS - WaveConvert Setup.exe     # Signed Windows installer
└── screenshots/
    └── preview.png
```

---

## Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/mantrariziya/WaveConvert.git
   cd WaveConvert
   ```
2. Install required Python packages:
   ```bash
   pip install pillow
   ```
3. Run the application:
   ```bash
   python MantOS_WaveConvert.py
   ```
4. Note: FFmpeg must be installed on your system `PATH` (or placed as `ffmpeg.exe` next to the script/executable).
5. Optional (Windows): Install via `MantOS - WaveConvert Setup.exe` (also available in **Releases**).

---

## Author

Mantra Riziya

[![Portfolio](https://img.shields.io/badge/Portfolio-mantos.in-22D3EE?style=flat&logo=googlechrome&logoColor=white)](https://mantos.in)
[![GitHub](https://img.shields.io/badge/GitHub-mantrariziya-181717?style=flat&logo=github)](https://github.com/mantrariziya)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-mantra--riziya-0A66C2?style=flat&logo=linkedin)](https://linkedin.com/in/mantra-riziya-7aa1752b6)
[![Email](https://img.shields.io/badge/Email-riziyamantra@gmail.com-D14836?style=flat&logo=gmail)](mailto:riziyamantra@gmail.com)

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
