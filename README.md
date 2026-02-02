# 🎵 Modern Dark Music Player

A sleek, aesthetic, and high-fidelity music player built with **Python**. This project features a modern dark UI inspired by top-tier streaming apps, utilizing **CustomTkinter** for the interface and **Pygame** for the audio engine.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-blueviolet?style=for-the-badge)
![Pygame](https://img.shields.io/badge/Audio-Pygame-yellow?style=for-the-badge)

## 📸 Screenshots

![App Interface](https://imgur.com/a/y39AexL)

## ✨ Key Features

* **Premium Dark UI:** Deep dark background (`#09090b`) with vivid violet accents (`#7c5dfa`).
* **Custom Playlist Engine:**
    * Parses **Artist** and **Title** from filenames automatically.
    * Displays real-time song duration.
    * **Visual feedback:** Active tracks are highlighted in purple.
* **Smart Controls:**
    * **Seek Slider:** Smooth scrubbing through the track using `pygame` absolute positioning.
    * **Double-Click:** Instantly play any track from the list.
    * **Auto-Play:** Automatically moves to the next song when the current one ends.
* **Format Support:** Supports `.mp3` and `.wav` formats.
* **Folder Management:** Easy directory selection via a built-in dialog.

## 🛠️ Built With

* **[CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)** - For modern, rounded UI components.
* **[Pygame](https://www.pygame.org/)** - For robust audio playback and mixer control.
* **[Mutagen](https://mutagen.readthedocs.io/)** - For extracting audio metadata (track length).

## 🚀 Getting Started

Follow these instructions to get the project up and running on your local machine.

### Prerequisites

Ensure you have Python installed. Then, install the required dependencies:

```bash
pip install customtkinter pygame mutagen
```
✨Installation
Clone the repository:

Bash
git clone [https://github.com/PlsUseGoogle/MyMusicPlayer.git](https://github.com/PlsUseGoogle/MyMusicPlayer.git)
Navigate to the project directory:

Bash
cd dark-music-player
Run the application:

Bash
python main.py
🎮 How to Use
Click the Folder Icon (📁) in the top-left corner.

Select a directory on your computer containing music files.

The playlist will populate automatically.

Double-click a song card to start playing.

Use the Seek Slider to jump to a specific part of the song.

Use the control buttons at the bottom to Pause, Resume, or Skip tracks.

🤝 Contributing
Contributions are what make the open-source community such an amazing place to learn, inspire, and create. Any contributions you make are greatly appreciated.

Fork the Project.

Create your Feature Branch (git checkout -b feature/AmazingFeature).

Commit your Changes (git commit -m 'Add some AmazingFeature').

Push to the Branch (git push origin feature/AmazingFeature).

Open a Pull Request.

📄 License
Distributed under the MIT License. See LICENSE for more information.