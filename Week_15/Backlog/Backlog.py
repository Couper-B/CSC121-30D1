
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
        self.root.geometry("950x650")
        self.root.minsize(800, 550)
        # Main data collection
        self.games = []
        # Load previously saved games
        self.load_games()
        # Build the graphical interface
        self.create_widgets()
        # Display saved games and statistics
        self.refresh_library()
        # Save data when the application closes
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
            # Validate individual records
            for game in data:
                if not isinstance(game, dict):
                    raise ValueError("Invalid game record.")
                if not all(key in game for key in
                           ("title", "platform", "genre",
                            "status", "date_added")):
                    raise ValueError("Incomplete game record.")
                if game["status"] not in (
                    "Not Started", "Playing", "Completed"
                ):
                    raise ValueError("Invalid game status.")
            self.games = data
        except (OSError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror(
                "Loading Error",
                f"Could not load game library:\n{error}"
            )

    def save_games(self):
        """Save the current collection to JSON."""
        try:
            with DATA_FILE.open("w", encoding="utf-8") as file:
                json.dump(self.games, file, indent=4)
            return True
        except OSError as error:
            messagebox.showerror(
                "Saving Error",
                f"Could not save game library:\n{error}"
            )
            return False

    def create_widgets(self):
        """Create all graphical interface elements."""
        # Main heading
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
        # Game title
        ttk.Label(entry_frame, text="Game Title:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        self.title_entry = ttk.Entry(entry_frame, width=25)
        self.title_entry.grid(row=0, column=1, padx=5)
        # Platform
        ttk.Label(entry_frame, text="Platform:").grid(
            row=0, column=2, padx=5, pady=5, sticky="w"
        )
        self.platform_entry = ttk.Entry(entry_frame, width=20)
        self.platform_entry.grid(row=0, column=3, padx=5)
        # Genre
        ttk.Label(entry_frame, text="Genre:").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        self.genre_entry = ttk.Entry(entry_frame, width=25)
        self.genre_entry.grid(row=1, column=1, padx=5)
        # Initial status
        ttk.Label(entry_frame, text="Status:").grid(
            row=1, column=2, padx=5, pady=5, sticky="w"
        )
        self.status_var = tk.StringVar(value="Not Started")
        self.status_dropdown = ttk.Combobox(
            entry_frame,
            textvariable=self.status_var,
            values=["Not Started", "Playing", "Completed"],
            state="readonly",
            width=17
        )
        self.status_dropdown.grid(row=1, column=3, padx=5)
        # Add game button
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
        columns = (
            "title", "platform", "genre", "status", "date_added"
        )
        self.game_table = ttk.Treeview(
            library_frame,
            columns=columns,
            show="headings",
            height=12
        )
        self.game_table.heading("title", text="Game Title")
        self.game_table.heading("platform", text="Platform")
        self.game_table.heading("genre", text="Genre")
        self.game_table.heading("status", text="Status")
        self.game_table.heading("date_added", text="Date Added")
        self.game_table.column("title", width=220)
        self.game_table.column("platform", width=120)
        self.game_table.column("genre", width=130)
        self.game_table.column("status", width=120)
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
        # Library controls
        controls_frame = ttk.Frame(self.root)
        controls_frame.pack(pady=5)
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
        # Statistics section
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
        """Collect game information and add it."""
        title = self.title_entry.get().strip()
        platform = self.platform_entry.get().strip()
        genre = self.genre_entry.get().strip()
        status = self.status_var.get()
        # Validate required fields
        if not title or not platform or not genre:
            messagebox.showwarning(
                "Missing Information",
                "Please complete all game information."
            )
            return
        # Create a game record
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
        # Clear the entry fields
        self.title_entry.delete(0, tk.END)
        self.platform_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.refresh_library()
        messagebox.showinfo(
            "Success",
            f"{title} was added to your library!"
        )

    def refresh_library(self):
        """Refresh the game table and statistics."""
        # Clear existing table entries
        for item in self.game_table.get_children():
            self.game_table.delete(item)
        # Populate table from the game collection
        for index, game in enumerate(self.games):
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

    def update_game(self):
        """Change the status of a selected game."""
        selection = self.game_table.selection()
        if not selection:
            messagebox.showwarning(
                "No Selection",
                "Please select a game first."
            )
            return
        index = int(selection[0])
        old_status = self.games[index]["status"]
        new_status = self.update_status_var.get()
        self.games[index]["status"] = new_status
        if not self.save_games():
            self.games[index]["status"] = old_status
            return
        self.refresh_library()
        messagebox.showinfo(
            "Updated",
            "Game status updated successfully!"
        )

    def delete_game(self):
        """Remove a selected game from the collection."""
        selection = self.game_table.selection()
        if not selection:
            messagebox.showwarning(
                "No Selection",
                "Please select a game first."
            )
            return
        index = int(selection[0])
        title = self.games[index]["title"]
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete {title}?"
        )
        if confirm:
            removed_game = self.games.pop(index)
            if not self.save_games():
                self.games.insert(index, removed_game)
                return
            self.refresh_library()

    def update_statistics(self):
        """Calculate collection statistics."""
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
        # Prevent division by zero
        if total_games > 0:
            completion_rate = (
                completed / total_games
            ) * 100
        else:
            completion_rate = 0
        self.stats_label.config(
            text=(
                f"Total Games: {total_games}    |    "
                f"Completed: {completed}    |    "
                f"Playing: {playing}    |    "
                f"Not Started: {not_started}    |    "
                f"Completion: {completion_rate:.1f}%"
            )
        )

    def close_app(self):
        """Save data before closing the application."""
        if self.save_games():
            self.root.destroy()

# Start the application
if __name__ == "__main__":
    root = tk.Tk()
    app = GameBacklogManager(root)
    root.mainloop()
