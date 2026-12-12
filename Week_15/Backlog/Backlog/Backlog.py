
import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path
from datetime import datetime


# Permanent storage location
DATA_FILE = Path(__file__).with_name("games.json")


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

    def load_games(self):
        """Load saved games from JSON storage."""

        if not DATA_FILE.exists():
            return

        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Invalid game data format.")

            required_fields = {
                "title", "platform", "genre",
                "status", "date_added"
            }

            valid_statuses = {
                "Not Started", "Playing", "Completed"
            }

            for game in data:
                if not isinstance(game, dict):
                    raise ValueError("Invalid game record.")

                if not required_fields.issubset(game):
                    raise ValueError("Incomplete game record.")

                if not all(
                    isinstance(game[field], str)
                    for field in required_fields
                ):
                    raise ValueError("Invalid game information.")

                if not all(
                    game[field].strip()
                    for field in required_fields
                ):
                    raise ValueError("Empty game information.")

                if game["status"] not in valid_statuses:
                    raise ValueError("Invalid game status.")

            self.games = data

        except (OSError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror(
                "Loading Error",
                f"Could not load game library:\n{error}"
            )

    def save_games(self):
        """Save games safely to permanent JSON storage."""

        temp_file = DATA_FILE.with_suffix(".tmp")

        try:
            with temp_file.open("w", encoding="utf-8") as file:
                json.dump(self.games, file, indent=4)

            # Replace the previous file after successful writing
            temp_file.replace(DATA_FILE)

            return True

        except OSError as error:
            messagebox.showerror(
                "Saving Error",
                f"Could not save game library:\n{error}"
            )
            return False

    def create_widgets(self):
        """Create the graphical interface."""

        heading = ttk.Label(
            self.root,
            text="VIDEO GAME BACKLOG MANAGER",
            font=("Arial", 20, "bold")
        )
        heading.pack(pady=15)

        # Game entry section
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
            values=["Not Started", "Playing", "Completed"],
            state="readonly",
            width=17
        ).grid(row=1, column=3, padx=5)

        ttk.Button(
            entry_frame,
            text="Add Game",
            command=self.add_game
        ).grid(row=2, column=0, columnspan=4, pady=10)

        # Library section
        library_frame = ttk.LabelFrame(
            self.root,
            text="My Game Library",
            padding=10
        )
        library_frame.pack(
            fill="both", expand=True, padx=15, pady=10
        )

        # Filtering and sorting controls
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

        self.sort_var = tk.StringVar(
            value="Date Added"
        )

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

        for column, heading in headings.items():
            self.game_table.heading(
                column, text=heading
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
            values=["Not Started", "Playing", "Completed"],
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

    def add_game(self):
        """Add a new game to the collection."""

        title = self.title_entry.get().strip()
        platform = self.platform_entry.get().strip()
        genre = self.genre_entry.get().strip()
        status = self.status_var.get()

        if not title or not platform or not genre:
            messagebox.showwarning(
                "Missing Information",
                "Please complete all game information."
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
        """Apply filters and sorting, then refresh the table."""

        # Update available genres
        genres = sorted({
            game["genre"]
            for game in self.games
        }, key=str.casefold)

        genre_options = ["All Genres"] + genres

        self.genre_filter["values"] = genre_options

        if self.genre_filter_var.get() not in genre_options:
            self.genre_filter_var.set("All Genres")

        # Apply genre filtering
        selected_genre = self.genre_filter_var.get()

        filtered_games = [
            game for game in self.games
            if selected_genre == "All Genres"
            or game["genre"] == selected_genre
        ]

        # Apply alphabetical sorting when selected
        if self.sort_var.get() == "Title (A-Z)":
            filtered_games.sort(
                key=lambda game: game["title"].casefold()
            )

        # Preserve the displayed records for selection
        self.visible_games = filtered_games

        # Clear existing table rows
        for item in self.game_table.get_children():
            self.game_table.delete(item)

        # Display the filtered and sorted collection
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
        """Return the actual game selected in the visible table."""

        selection = self.game_table.selection()

        if not selection:
            messagebox.showwarning(
                "No Selection",
                "Please select a game first."
            )
            return None

        visible_index = int(selection[0])

        return self.visible_games[visible_index]

    def update_game(self):
        """Update the status of a selected game."""

        game = self.get_selected_game()

        if game is None:
            return

        old_status = game["status"]
        game["status"] = self.update_status_var.get()

        if not self.save_games():
            game["status"] = old_status
            return

        self.refresh_library()

        messagebox.showinfo(
            "Updated",
            "Game status updated successfully!"
        )

    def delete_game(self):
        """Delete a selected game from the collection."""

        game = self.get_selected_game()

        if game is None:
            return

        title = game["title"]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete {title}?"
        )

        if confirm:
            original_index = next(
                index for index, item in enumerate(self.games)
                if item is game
            )

            removed_game = self.games.pop(original_index)

            if not self.save_games():
                self.games.insert(original_index, removed_game)
                return

            self.refresh_library()

    def update_statistics(self):
        """Calculate statistics for the entire collection."""

        total_games = len(self.games)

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
            completed / total_games * 100
            if total_games > 0 else 0
        )

        self.stats_label.config(
            text=(
                f"Total Games: {total_games}   |   "
                f"Completed: {completed}   |   "
                f"Playing: {playing}   |   "
                f"Not Started: {not_started}   |   "
                f"Completion: {completion_rate:.1f}%"
            )
        )

    def close_app(self):
        """Save the collection before exiting."""

        if self.save_games():
            self.root.destroy()


# Application entry point
if __name__ == "__main__":
    root = tk.Tk()
    app = GameBacklogManager(root)
    root.mainloop()
