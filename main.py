import customtkinter as ctk
import pygame
import os
from tkinter import filedialog
from mutagen.mp3 import MP3
import time

# --- COLOR CONFIGURATION ---
COLOR_BG = "#09090b"  # Main Background
COLOR_CARD = "#121212"  # Default Card Background
COLOR_ACCENT = "#7c5dfa"  # Purple Accent
COLOR_TEXT_MAIN = "#FFFFFF"
COLOR_TEXT_SUB = "#888888"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class SongWidget(ctk.CTkFrame):
    """
    Widget representing a single song row.
    Fixed: Uses .grid() for layout and direct event binding for double-click.
    """

    def __init__(self, master, index, filename, duration_str, command):
        super().__init__(master, fg_color="transparent", corner_radius=10, height=60)
        self.pack(fill="x", pady=2, padx=5)

        self.command = command
        self.index = index

        # Configure Grid Layout (3 columns)
        self.grid_columnconfigure(0, weight=0)  # Icon
        self.grid_columnconfigure(1, weight=1)  # Text (expands)
        self.grid_columnconfigure(2, weight=0)  # Time

        # 1. Icon (Note symbol)
        self.icon_frame = ctk.CTkFrame(self, width=45, height=45, corner_radius=10, fg_color="#333333")
        self.icon_frame.grid(row=0, column=0, rowspan=2, padx=10, pady=8)
        # Prevent frame from shrinking to fit label
        self.icon_frame.grid_propagate(False)

        self.note = ctk.CTkLabel(self.icon_frame, text="♪", text_color="white", font=("Arial", 20))
        self.note.place(relx=0.5, rely=0.5, anchor="center")

        # 2. Parse Filename
        clean_name = os.path.splitext(filename)[0]
        if " - " in clean_name:
            artist, title = clean_name.split(" - ", 1)
        else:
            artist, title = "Unknown Artist", clean_name

        # 3. Title (Row 0)
        self.title_lbl = ctk.CTkLabel(self, text=title, font=("Roboto", 14, "bold"),
                                      text_color=COLOR_TEXT_MAIN, anchor="w")
        self.title_lbl.grid(row=0, column=1, sticky="sw", padx=(0, 10), pady=(5, 0))

        # 4. Artist (Row 1)
        self.artist_lbl = ctk.CTkLabel(self, text=artist, font=("Roboto", 12),
                                       text_color=COLOR_TEXT_SUB, anchor="w")
        self.artist_lbl.grid(row=1, column=1, sticky="nw", padx=(0, 10))

        # 5. Time (Right side)
        self.time_lbl = ctk.CTkLabel(self, text=duration_str, font=("Roboto", 12),
                                     text_color=COLOR_TEXT_SUB)
        self.time_lbl.grid(row=0, column=2, rowspan=2, padx=15)

        # --- BINDING EVENTS (The Fix) ---
        # Bind double-click to EVERYTHING so the user can click anywhere
        self.bind("<Double-Button-1>", self.on_double_click)
        self.title_lbl.bind("<Double-Button-1>", self.on_double_click)
        self.artist_lbl.bind("<Double-Button-1>", self.on_double_click)
        self.time_lbl.bind("<Double-Button-1>", self.on_double_click)
        self.icon_frame.bind("<Double-Button-1>", self.on_double_click)
        self.note.bind("<Double-Button-1>", self.on_double_click)

        # Optional: Hover effect
        self.bind("<Enter>", lambda e: self.on_hover(True))
        self.bind("<Leave>", lambda e: self.on_hover(False))

    def on_double_click(self, event):
        """Triggers the play command"""
        self.command(self.index)

    def on_hover(self, is_hovering):
        """Simple hover effect if not active"""
        if self.cget("fg_color") != COLOR_ACCENT:
            self.configure(fg_color="#1f1f1f" if is_hovering else "transparent")

    def set_active(self, active):
        """Highlights the row in purple"""
        if active:
            self.configure(fg_color=COLOR_ACCENT)
            self.title_lbl.configure(text_color="white")
            self.artist_lbl.configure(text_color="#DDDDDD")
            self.time_lbl.configure(text_color="#DDDDDD")
            self.icon_frame.configure(fg_color="white")
            self.note.configure(text_color=COLOR_ACCENT)
        else:
            self.configure(fg_color="transparent")
            self.title_lbl.configure(text_color=COLOR_TEXT_MAIN)
            self.artist_lbl.configure(text_color=COLOR_TEXT_SUB)
            self.time_lbl.configure(text_color=COLOR_TEXT_SUB)
            self.icon_frame.configure(fg_color="#333333")
            self.note.configure(text_color="white")


class MusicPlayerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Dark Music UI")
        self.geometry("400x750")
        self.configure(fg_color=COLOR_BG)
        self.resizable(False, False)

        pygame.init()
        pygame.mixer.init()

        # Data
        self.playlist_files = []
        self.playlist_widgets = []
        self.current_index = -1
        self.is_playing = False
        self.song_length = 0
        self.current_pos_offset = 0

        # --- HEADER ---
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", padx=20, pady=15)

        self.btn_folder = ctk.CTkButton(self.header, text="📁", width=40, height=40,
                                        fg_color="#222222", hover_color="#333333",
                                        font=("Arial", 18), command=self.select_folder)
        self.btn_folder.pack(side="left")

        self.lbl_header = ctk.CTkLabel(self.header, text="My Playlist", font=("Roboto", 18, "bold"), text_color="white")
        self.lbl_header.pack(side="left", fill="x", expand=True)

        self.btn_menu = ctk.CTkButton(self.header, text="☰", width=40, height=40,
                                      fg_color="#222222", hover_color="#333333", font=("Arial", 18))
        self.btn_menu.pack(side="right")

        # --- PLAYLIST (SCROLLABLE) ---
        self.scroll_area = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_area.pack(fill="both", expand=True, padx=10, pady=(0, 20))

        # --- PLAYER CONTROLS ---
        self.player_frame = ctk.CTkFrame(self, fg_color="transparent", height=180)
        self.player_frame.pack(fill="x", side="bottom", padx=20, pady=20)

        # Timeline
        self.time_frame = ctk.CTkFrame(self.player_frame, fg_color="transparent")
        self.time_frame.pack(fill="x", pady=(0, 5))

        self.lbl_cur_time = ctk.CTkLabel(self.time_frame, text="00:00", font=("Roboto", 11), text_color=COLOR_TEXT_SUB)
        self.lbl_cur_time.pack(side="left")

        self.lbl_total_time = ctk.CTkLabel(self.time_frame, text="00:00", font=("Roboto", 11),
                                           text_color=COLOR_TEXT_SUB)
        self.lbl_total_time.pack(side="right")

        self.slider = ctk.CTkSlider(self.player_frame, from_=0, to=100, height=16,
                                    fg_color="#333333", progress_color=COLOR_ACCENT,
                                    button_color="white", button_hover_color="#E0E0E0",
                                    command=self.on_seek)
        self.slider.set(0)
        self.slider.pack(fill="x", pady=(0, 20))

        # Buttons
        self.controls = ctk.CTkFrame(self.player_frame, fg_color="transparent")
        self.controls.pack()

        self.btn_repeat = ctk.CTkButton(self.controls, text="↻", width=40, fg_color="transparent", text_color="white",
                                        font=("Arial", 20))
        self.btn_repeat.grid(row=0, column=0, padx=10)

        self.btn_prev = ctk.CTkButton(self.controls, text="⏮", width=40, fg_color="#222222", hover_color="#333333",
                                      font=("Arial", 16), command=self.prev_song)
        self.btn_prev.grid(row=0, column=1, padx=10)

        self.btn_play = ctk.CTkButton(self.controls, text="▶", width=70, height=70, corner_radius=25,
                                      fg_color=COLOR_ACCENT, hover_color="#6A4BD6",
                                      font=("Arial", 30), command=self.toggle_play)
        self.btn_play.grid(row=0, column=2, padx=15)

        self.btn_next = ctk.CTkButton(self.controls, text="⏭", width=40, fg_color="#222222", hover_color="#333333",
                                      font=("Arial", 16), command=self.next_song)
        self.btn_next.grid(row=0, column=3, padx=10)

        self.btn_shuffle = ctk.CTkButton(self.controls, text="⤨", width=40, fg_color="transparent", text_color="white",
                                         font=("Arial", 20))
        self.btn_shuffle.grid(row=0, column=4, padx=10)

        self.update_progress()

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            os.chdir(folder)
            self.playlist_files = [f for f in os.listdir() if f.lower().endswith(('.mp3', '.wav'))]
            self.build_playlist_ui()

    def build_playlist_ui(self):
        # Clear old widgets
        for widget in self.scroll_area.winfo_children():
            widget.destroy()
        self.playlist_widgets.clear()

        # Build new list
        for idx, file in enumerate(self.playlist_files):
            try:
                audio = MP3(file)
                length = audio.info.length
                mins, secs = divmod(length, 60)
                dur_str = f"{int(mins)}:{int(secs):02d}"
            except:
                dur_str = "--:--"

            # Create widget
            item = SongWidget(self.scroll_area, idx, file, dur_str, self.play_index)
            self.playlist_widgets.append(item)

    def play_index(self, index):
        if 0 <= index < len(self.playlist_files):
            self.current_index = index
            file = self.playlist_files[index]
            self.current_pos_offset = 0

            pygame.mixer.music.load(file)
            pygame.mixer.music.play()
            self.is_playing = True
            self.btn_play.configure(text="⏸")

            try:
                self.song_length = MP3(file).info.length
                self.slider.configure(to=self.song_length)
                self.lbl_total_time.configure(text=time.strftime('%M:%S', time.gmtime(self.song_length)))
            except:
                self.song_length = 0

            self.update_active_visuals()

    def update_active_visuals(self):
        for i, widget in enumerate(self.playlist_widgets):
            widget.set_active(i == self.current_index)

    def toggle_play(self):
        if not self.playlist_files: return

        if self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False
            self.btn_play.configure(text="▶")
        else:
            if self.current_index == -1:
                self.play_index(0)
            else:
                pygame.mixer.music.unpause()
                self.is_playing = True
                self.btn_play.configure(text="⏸")

    def next_song(self):
        if self.playlist_files:
            new_idx = (self.current_index + 1) % len(self.playlist_files)
            self.play_index(new_idx)

    def prev_song(self):
        if self.playlist_files:
            new_idx = (self.current_index - 1) % len(self.playlist_files)
            self.play_index(new_idx)

    def on_seek(self, value):
        if self.is_playing and self.current_index != -1:
            pygame.mixer.music.play(start=float(value))
            self.current_pos_offset = float(value)

    def update_progress(self):
        if self.is_playing:
            current_time = (pygame.mixer.music.get_pos() / 1000) + self.current_pos_offset
            self.slider.set(current_time)
            self.lbl_cur_time.configure(text=time.strftime('%M:%S', time.gmtime(current_time)))

            if self.song_length > 0 and current_time >= self.song_length - 1:
                self.next_song()

        self.after(1000, self.update_progress)


if __name__ == "__main__":
    app = MusicPlayerApp()
    app.mainloop()