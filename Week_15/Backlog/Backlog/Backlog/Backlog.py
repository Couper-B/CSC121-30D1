
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import tempfile

from pathlib import Path
from datetime import datetime

DATA_FILE = Path(__file__).with_name("games.json")
VALID_STATUSES = {
    "Not Started",
    "Playing",
    "Completed"
}
REQUIRED_FIELDS = {
    "title",
    "platform",
    "genre",
    "status",
    "date_added"
}

class GameBacklogManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Game Backlog Manager")
        self.root.geometry("1050x700")
        self.root.minsize(850, 600)
        self.games = []
        self.visible_games = []
        self.load_games()
        self.create_widgets()
        self.refresh_library()
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
    # ----------------------------------------
    # DATA VALIDATION
    # ----------------------------------------
    def validate_game(self, game):
        """Check whether a game record contains valid information."""
        if not isinstance(game, dict):
            return False
        if not REQUIRED_FIELDS.issubset(game):
            return False
        for field in REQUIRED_FIELDS:
            value = game[field]
            if not isinstance(value, str):
                return False
            if not value.strip():
                return False
        if game["status"] not in VALID_STATUSES:
            return False
        try:
            datetime.strptime(game["date_added"], "%Y-%m-%d")
        except ValueError:
            return False
        return True
    # ----------------------------------------
    # PERMANENT STORAGE
    # ----------------------------------------
    def load_games(self):
        """Load and validate saved games."""
        if not DATA_FILE.exists():
            return
        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("The JSON root must contain a list.")
            valid_games = []
            invalid_count = 0
            for game in data:
                if self.validate_game(game):
                    valid_games.append(game)
                else:
                    invalid_count += 1
            self.games = valid_games
            if invalid_count:
                messagebox.showwarning(
                    "Data Warning",
                    f"{invalid_count} invalid game record(s) "
                    "were skipped.\n\n"
                    "Your original JSON file has not been changed. "
                    "Back it up before saving any changes."
                )
        except (OSError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror(
                "Loading Error",
                f"Could not load your game library:\n{error}"
            )
    def save_games(self):
        """Save data using a temporary file and atomic replacement."""
        temp_path = None
        try:
            # Validate all records before saving
            if not all(self.validate_game(game) for game in self.games):
                raise ValueError(
                    "The collection contains invalid game records."
                )
            # Create a temporary file in the same directory
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=DATA_FILE.parent,
                suffix=".tmp",
                delete=False
            ) as temp_file:
                temp_path = Path(temp_file.name)
                json.dump(
                    self.games,
                    temp_file,
                    indent=4,
                    ensure_ascii=False
                )
                temp_file.flush()
                os.fsync(temp_file.fileno())
            # Replace the original only after writing succeeds
            os.replace(temp_path, DATA_FILE)
            return True
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror(
                "Saving Error",
                f"Your changes could not be saved:\n{error}"
            )
            return False
        finally:
            # Remove leftover temporary files
            if temp_path is not None and temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass
    # ----------------------------------------
    # GRAPHICAL INTERFACE
    # ----------------------------------------
    def create_widgets(self):
        heading = ttk.Label(
            self.root,
            text="VIDEO GAME BACKLOG MANAGER",
            font=("Arial", 20, "bold")
        )
        heading.pack(pady=15)
        entry_frame = ttk.LabelFrame(
            self.root,
            text="Add a New Game",
            padding=12
        )
        entry_frame.pack(fill="x", padx=15, pady=5)
        ttk.Label(entry_frame, text="Game Title:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        self.title_entry = ttk.Entry(entry_frame, width=25)
        self.title_entry.grid(row=0, column=1, padx=5)
        ttk.Label(entry_frame, text="Platform:").grid(
            row=0, column=2, padx=5, pady=5, sticky="w"
        )
        self.platform_entry = ttk.Entry(entry_frame, width=20)
        self.platform_entry.grid(row=0, column=3, padx=5)
        ttk.Label(entry_frame, text="Genre:").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        self.genre_entry = ttk.Entry(entry_frame, width=25)
        self.genre_entry.grid(row=1, column=1, padx=5)
        ttk.Label(entry_frame, text="Status:").grid(
            row=1, column=2, padx=5, pady=5, sticky="w"
        )
        self.status_var = tk.StringVar(value="Not Started")
        ttk.Combobox(
            entry_frame,
            textvariable=self.status_var,
            values=sorted(VALID_STATUSES),
            state="readonly",
            width=17
        ).grid(row=1, column=3, padx=5)
        ttk.Button(
            entry_frame,
            text="Add Game",
            command=self.add_game
        ).grid(row=2, column=0, columnspan=4, pady=10)
        # Library and filtering
        library_frame = ttk.LabelFrame(
            self.root,
            text="My Game Library",
            padding=10
        )
        library_frame.pack(
            fill="both", expand=True, padx=15, pady=10
        )
        filter_frame = ttk.Frame(library_frame)
        filter_frame.pack(fill="x", pady=5)
        ttk.Label(
            filter_frame,
            text="Filter by Genre:"
        ).pack(side="left", padx=5)
        self.genre_filter_var = tk.StringVar(
            value="All Genres"
        )
        self.genre_filter = ttk.Combobox(
            filter_frame,
            textvariable=self.genre_filter_var,
            state="readonly",
            width=18
        )
        self.genre_filter.pack(side="left", padx=5)
        self.genre_filter.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_library()
        )
        ttk.Label(
            filter_frame,
            text="Sort By:"
        ).pack(side="left", padx=5)
        self.sort_var = tk.StringVar(value="Date Added")
        self.sort_dropdown = ttk.Combobox(
            filter_frame,
            textvariable=self.sort_var,
            values=["Date Added", "Title (A-Z)"],
            state="readonly",
            width=18
        )
        self.sort_dropdown.pack(side="left", padx=5)
        self.sort_dropdown.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_library()
        )
        # Game table
        columns = (
            "title", "platform", "genre",
            "status", "date_added"
        )
        self.game_table = ttk.Treeview(
            library_frame,
            columns=columns,
            show="headings",
            height=12
        )
        headings = {
            "title": "Game Title",
            "platform": "Platform",
            "genre": "Genre",
            "status": "Status",
            "date_added": "Date Added"
        }
        for column, heading_text in headings.items():
            self.game_table.heading(
                column, text=heading_text
            )
        self.game_table.column("title", width=220)
        self.game_table.column("platform", width=130)
        self.game_table.column("genre", width=130)
        self.game_table.column("status", width=130)
        self.game_table.column("date_added", width=150)
        scrollbar = ttk.Scrollbar(
            library_frame,
            orient="vertical",
            command=self.game_table.yview
        )
        self.game_table.configure(
            yscrollcommand=scrollbar.set
        )
        self.game_table.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")
        # Update and delete controls
        controls_frame = ttk.Frame(self.root)
        controls_frame.pack(pady=8)
        ttk.Label(
            controls_frame,
            text="New Status:"
        ).grid(row=0, column=0, padx=5)
        self.update_status_var = tk.StringVar(
            value="Playing"
        )
        ttk.Combobox(
            controls_frame,
            textvariable=self.update_status_var,
            values=sorted(VALID_STATUSES),
            state="readonly",
            width=15
        ).grid(row=0, column=1, padx=5)
        ttk.Button(
            controls_frame,
            text="Update Selected Game",
            command=self.update_game
        ).grid(row=0, column=2, padx=5)
        ttk.Button(
            controls_frame,
            text="Delete Selected Game",
            command=self.delete_game
        ).grid(row=0, column=3, padx=5)
        # Statistics
        stats_frame = ttk.LabelFrame(
            self.root,
            text="Collection Statistics",
            padding=10
        )
        stats_frame.pack(fill="x", padx=15, pady=10)
        self.stats_label = ttk.Label(
            stats_frame,
            text="",
            font=("Arial", 11)
        )
        self.stats_label.pack()
    # ----------------------------------------
    # GAME MANAGEMENT
    # ----------------------------------------
    def add_game(self):
        """Validate and add a new game."""
        title = self.title_entry.get().strip()
        platform = self.platform_entry.get().strip()
        genre = self.genre_entry.get().strip()
        status = self.status_var.get()
        if not title or not platform or not genre:
            messagebox.showwarning(
                "Missing Information",
                "All fields must be completed."
            )
            return
        if status not in VALID_STATUSES:
            messagebox.showwarning(
                "Invalid Status",
                "Please select a valid game status."
            )
            return
        # Prevent duplicate title/platform combinations
        duplicate = any(
            game["title"].casefold() == title.casefold()
            and game["platform"].casefold() == platform.casefold()
            for game in self.games
        )
        if duplicate:
            messagebox.showwarning(
                "Duplicate Game",
                "This game is already in your library "
                "for that platform."
            )
            return
        game = {
            "title": title,
            "platform": platform,
            "genre": genre,
            "status": status,
            "date_added": datetime.now().strftime("%Y-%m-%d")
        }
        self.games.append(game)
        if not self.save_games():
            self.games.pop()
            return
        self.title_entry.delete(0, tk.END)
        self.platform_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.refresh_library()
        messagebox.showinfo(
            "Success",
            f"{title} was added successfully!"
        )
    def refresh_library(self):
        """Filter, sort, and display games."""
        genres = sorted(
            {game["genre"] for game in self.games},
            key=str.casefold
        )
        genre_options = ["All Genres"] + genres
        self.genre_filter["values"] = genre_options
        current_filter = self.genre_filter_var.get()
        # Keep the selected genre even if capitalization differs
        matching_genre = next(
            (
                genre for genre in genres
                if genre.casefold() == current_filter.casefold()
            ),
            None
        )
        if current_filter != "All Genres":
            if matching_genre is None:
                self.genre_filter_var.set("All Genres")
            else:
                self.genre_filter_var.set(matching_genre)
        selected_genre = self.genre_filter_var.get()
        filtered_games = [
            game for game in self.games
            if selected_genre == "All Genres"
            or game["genre"].casefold() == selected_genre.casefold()
        ]
        if self.sort_var.get() == "Title (A-Z)":
            filtered_games.sort(
                key=lambda game: game["title"].casefold()
            )
        self.visible_games = filtered_games
        for item in self.game_table.get_children():
            self.game_table.delete(item)
        for index, game in enumerate(self.visible_games):
            self.game_table.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    game["title"],
                    game["platform"],
                    game["genre"],
                    game["status"],
                    game["date_added"]
                )
            )
        self.update_statistics()
    def get_selected_game(self):
        """Safely retrieve the selected game."""
        selection = self.game_table.selection()
        if not selection:
            messagebox.showwarning(
                "No Selection",
                "Please select a game first."
            )
            return None
        try:
            index = int(selection[0])
            if index < 0 or index >= len(self.visible_games):
                raise IndexError("Invalid selection.")
            game = self.visible_games[index]
            if not any(item is game for item in self.games):
                raise ValueError("Game no longer exists.")
            return game
        except (ValueError, IndexError):
            messagebox.showerror(
                "Selection Error",
                "The selected game could not be found. "
                "Please refresh the library."
            )
            self.refresh_library()
            return None
    def update_game(self):
        """Update a selected game's status."""
        game = self.get_selected_game()
        if game is None:
            return
        new_status = self.update_status_var.get()
        if new_status not in VALID_STATUSES:
            messagebox.showwarning(
                "Invalid Status",
                "Please select a valid status."
            )
            return
        old_status = game["status"]
        game["status"] = new_status
        if not self.save_games():
            game["status"] = old_status
            return
        self.refresh_library()
        messagebox.showinfo(
            "Updated",
            "Game status updated successfully!"
        )
    def delete_game(self):
        """Delete a selected game safely."""
        game = self.get_selected_game()
        if game is None:
            return
        title = game["title"]
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete {title}?"
        )
        if not confirm:
            return
        original_index = next(
            index for index, item in enumerate(self.games)
            if item is game
        )
        removed_game = self.games.pop(original_index)
        if not self.save_games():
            self.games.insert(original_index, removed_game)
            return
        self.refresh_library()
    # ----------------------------------------
    # STATISTICS
    # ----------------------------------------
    def update_statistics(self):
        """Calculate collection statistics."""
        total = len(self.games)
        completed = sum(
            1 for game in self.games
            if game["status"] == "Completed"
        )
        playing = sum(
            1 for game in self.games
            if game["status"] == "Playing"
        )
        not_started = sum(
            1 for game in self.games
            if game["status"] == "Not Started"
        )
        completion_rate = (
            completed / total * 100
            if total > 0 else 0
        )
        self.stats_label.config(
            text=(
                f"Total Games: {total}   |   "
                f"Completed: {completed}   |   "
                f"Playing: {playing}   |   "
                f"Not Started: {not_started}   |   "
                f"Completion: {completion_rate:.1f}%"
            )
        )
    # ----------------------------------------
    # APPLICATION SHUTDOWN
    # ----------------------------------------
    def close_app(self):
        """Save data before closing."""
        if self.save_games():
            self.root.destroy()
# ----------------------------------------
# APPLICATION ENTRY POINT
# ----------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = GameBacklogManager(root)
    root.mainloop()