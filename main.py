import tkinter as tk
import time
from puzzle import Puzzle
from solver import astar

SIZE = 3
TILE = 150
GAP = 6
MARGIN = 20

COLORS = {
    "tile": "#3478F6",
    "tile_hint": "#E8A020",   # highlighted tile for hint
    "blank": "#E0E0DC",
    "text": "white",
    "bg": "#F5F5F0",
}

class PuzzleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("N-Puzzle — Play or let AI solve!")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS["bg"])

        self.puzzle = Puzzle(SIZE)
        self.puzzle.shuffle(30)
        self.state = self.puzzle.state[:]

        self.solution = None
        self.move_count = 0
        self.history = []        # for undo
        self.hint_tile = None    # index of tile to move for hint
        self.ai_running = False

        # --- timer ---
        self.start_time = time.time()
        self.timer_running = True

        # Canvas
        canvas_size = SIZE * TILE + (SIZE - 1) * GAP + 2 * MARGIN
        self.canvas = tk.Canvas(
            root, width=canvas_size, height=canvas_size,
            bg=COLORS["bg"], highlightthickness=0, cursor="hand2"
        )
        self.canvas.pack(pady=(20, 6))
        self.canvas.bind("<Button-1>", self.on_click)

        # Info label
        self.info_label = tk.Label(
            root, text="Click a tile to move it!",
            font=("Arial", 14), bg=COLORS["bg"], fg="#555"
        )
        self.info_label.pack(pady=2)

        # Stats row
        stats_frame = tk.Frame(root, bg=COLORS["bg"])
        stats_frame.pack(pady=4)

        self.move_label = tk.Label(
            stats_frame, text="Moves: 0",
            font=("Arial", 13, "bold"), bg=COLORS["bg"], fg="#333"
        )
        self.move_label.pack(side="left", padx=20)

        self.timer_label = tk.Label(
            stats_frame, text="Time: 0s",
            font=("Arial", 13, "bold"), bg=COLORS["bg"], fg="#333"
        )
        self.timer_label.pack(side="left", padx=20)

        # Buttons
        btn_frame = tk.Frame(root, bg=COLORS["bg"])
        btn_frame.pack(pady=14)

        tk.Button(
            btn_frame, text="💡 Hint", font=("Arial", 12),
            bg="#E8A020", fg="white", padx=14, pady=7,
            relief="flat", cursor="hand2", command=self.show_hint
        ).pack(side="left", padx=6)

        tk.Button(
            btn_frame, text="🤖 AI Solve", font=("Arial", 12),
            bg="#50B47A", fg="white", padx=14, pady=7,
            relief="flat", cursor="hand2", command=self.ai_solve
        ).pack(side="left", padx=6)

        tk.Button(
            btn_frame, text="↩ Undo", font=("Arial", 12),
            bg="#7A7A7A", fg="white", padx=14, pady=7,
            relief="flat", cursor="hand2", command=self.undo
        ).pack(side="left", padx=6)

        tk.Button(
            btn_frame, text="🔀 Shuffle", font=("Arial", 12),
            bg="#555", fg="white", padx=14, pady=7,
            relief="flat", cursor="hand2", command=self.reset
        ).pack(side="left", padx=6)

        self.draw_board()
        self.update_timer()

    # ── Drawing ──────────────────────────────────────────────

    def draw_board(self):
        self.canvas.delete("all")
        for i, val in enumerate(self.state):
            row, col = divmod(i, SIZE)
            x = MARGIN + col * (TILE + GAP)
            y = MARGIN + row * (TILE + GAP)

            if val == 0:
                self.canvas.create_rectangle(
                    x, y, x + TILE, y + TILE,
                    fill=COLORS["blank"], outline="", width=0
                )
            else:
                # Pick color — orange if this is the hint tile
                color = COLORS["tile_hint"] if i == self.hint_tile else COLORS["tile"]
                # Shadow
                self.canvas.create_rectangle(
                    x+3, y+3, x+TILE+3, y+TILE+3,
                    fill="#2255BB" if color == COLORS["tile"] else "#A05010",
                    outline="", width=0
                )
                self.canvas.create_rectangle(
                    x, y, x+TILE, y+TILE,
                    fill=color, outline="", width=0
                )
                self.canvas.create_text(
                    x + TILE//2, y + TILE//2,
                    text=str(val),
                    font=("Arial", 44, "bold"),
                    fill=COLORS["text"]
                )

    # ── Timer ────────────────────────────────────────────────

    def update_timer(self):
        if self.timer_running:
            elapsed = int(time.time() - self.start_time)
            self.timer_label.config(text=f"Time: {elapsed}s")
        self.root.after(1000, self.update_timer)

    # ── User click to move a tile ────────────────────────────

    def on_click(self, event):
        if self.ai_running:
            return   # ignore clicks while AI is animating

        col = (event.x - MARGIN) // (TILE + GAP)
        row = (event.y - MARGIN) // (TILE + GAP)

        if not (0 <= row < SIZE and 0 <= col < SIZE):
            return

        clicked_index = row * SIZE + col
        blank_index = self.state.index(0)

        # Check if clicked tile is adjacent to blank
        blank_row, blank_col = divmod(blank_index, SIZE)
        click_row, click_col = divmod(clicked_index, SIZE)

        is_adjacent = (
            (abs(blank_row - click_row) == 1 and blank_col == click_col) or
            (abs(blank_col - click_col) == 1 and blank_row == click_row)
        )

        if is_adjacent:
            self.history.append(self.state[:])   # save for undo
            new_state = self.state[:]
            new_state[blank_index], new_state[clicked_index] = (
                new_state[clicked_index], new_state[blank_index]
            )
            self.state = new_state
            self.move_count += 1
            self.hint_tile = None   # clear hint highlight after a move
            self.move_label.config(text=f"Moves: {self.move_count}")
            self.draw_board()
            self.check_win()

    # ── Win check ────────────────────────────────────────────

    def check_win(self):
        if self.puzzle.is_goal(self.state):
            self.timer_running = False
            elapsed = int(time.time() - self.start_time)
            self.info_label.config(
                text=f"🎉 You solved it! {self.move_count} moves in {elapsed}s!"
            )

    # ── Hint ─────────────────────────────────────────────────

    def show_hint(self):
        if self.ai_running:
            return
        solution = astar(self.puzzle, self.state)
        if solution and len(solution) > 0:
            next_state = solution[0]
            # Find which tile moved (the one that's now in the blank's old position)
            blank_pos = self.state.index(0)
            self.hint_tile = next_state.index(self.state[blank_pos])
            # If 0 moved the other way, look for changed position
            for idx in range(len(self.state)):
                if self.state[idx] != next_state[idx] and self.state[idx] != 0:
                    self.hint_tile = idx
                    break
            self.info_label.config(text="💡 Move the orange tile!")
            self.draw_board()
        else:
            self.info_label.config(text="Already at goal!")

    # ── AI Solve ─────────────────────────────────────────────

    def ai_solve(self):
        if self.ai_running:
            return
        self.info_label.config(text="AI is thinking... ⏳")
        self.hint_tile = None
        self.root.update()

        solution = astar(self.puzzle, self.state)
        if not solution:
            self.info_label.config(text="No solution found!")
            return

        self.info_label.config(text=f"AI solving in {len(solution)} moves...")
        self.ai_running = True
        self.animate(solution, 0)

    def animate(self, solution, step):
        if step < len(solution):
            self.state = solution[step]
            self.move_count += 1
            self.move_label.config(text=f"Moves: {self.move_count}")
            self.draw_board()
            self.root.after(320, self.animate, solution, step + 1)
        else:
            self.ai_running = False
            self.timer_running = False
            elapsed = int(time.time() - self.start_time)
            self.info_label.config(
                text=f"✅ AI solved it! {self.move_count} total moves in {elapsed}s."
            )

    # ── Undo ─────────────────────────────────────────────────

    def undo(self):
        if self.ai_running or not self.history:
            return
        self.state = self.history.pop()
        self.move_count = max(0, self.move_count - 1)
        self.hint_tile = None
        self.move_label.config(text=f"Moves: {self.move_count}")
        self.info_label.config(text="↩ Move undone.")
        self.draw_board()

    # ── Reset ─────────────────────────────────────────────────

    def reset(self):
        self.puzzle.shuffle(30)
        self.state = self.puzzle.state[:]
        self.solution = None
        self.move_count = 0
        self.history = []
        self.hint_tile = None
        self.ai_running = False
        self.start_time = time.time()
        self.timer_running = True
        self.move_label.config(text="Moves: 0")
        self.info_label.config(text="Click a tile to move it!")
        self.draw_board()

if __name__ == "__main__":
    root = tk.Tk()
    app = PuzzleApp(root)
    root.mainloop()