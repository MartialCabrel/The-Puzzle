import tkinter as tk
import time
from PIL import Image, ImageTk
from puzzle import Puzzle
from solver import astar

SIZE = 3
TILE = 150
GAP = 4
MARGIN = 20
THUMB_SIZE = 180                     # size of the reference image preview

IMAGE_PATH = "WhatsApp Image 2025-09-25 à 07.56.08_90731f0e.jpg"   

class ImagePuzzleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Puzzle — Play or let AI solve!")
        self.root.resizable(False, False)
        self.root.configure(bg="#F5F5F0")

        self.puzzle = Puzzle(SIZE)
        self.tiles = self.load_tiles()          # loads tiles and stores full image

        self.puzzle.shuffle(40)
        self.state = self.puzzle.state[:]

        self.move_count = 0
        self.history = []
        self.hint_tile = None
        self.ai_running = False
        self.start_time = time.time()
        self.timer_running = True

        # ── Layout: main container with canvas (left) and reference image (right) ──
        main_container = tk.Frame(root, bg="#F5F5F0")
        main_container.pack(pady=(20, 6))

        # Left side: puzzle canvas
        canvas_size = SIZE * TILE + (SIZE - 1) * GAP + 2 * MARGIN
        self.canvas = tk.Canvas(
            main_container, width=canvas_size, height=canvas_size,
            bg="#F5F5F0", highlightthickness=0, cursor="hand2"
        )
        self.canvas.pack(side="left", padx=(0, 20))
        self.canvas.bind("<Button-1>", self.on_click)

        # Right side: reference image panel
        self.create_reference_panel(main_container)

        # Info label (below main container)
        self.info_label = tk.Label(
            root, text="Click a tile to move it!",
            font=("Arial", 14), bg="#F5F5F0", fg="#555"
        )
        self.info_label.pack(pady=2)

        # Stats
        stats_frame = tk.Frame(root, bg="#F5F5F0")
        stats_frame.pack(pady=4)

        self.move_label = tk.Label(
            stats_frame, text="Moves: 0",
            font=("Arial", 13, "bold"), bg="#F5F5F0", fg="#333"
        )
        self.move_label.pack(side="left", padx=20)

        self.timer_label = tk.Label(
            stats_frame, text="Time: 0s",
            font=("Arial", 13, "bold"), bg="#F5F5F0", fg="#333"
        )
        self.timer_label.pack(side="left", padx=20)

        # Buttons
        btn_frame = tk.Frame(root, bg="#F5F5F0")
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

    # ── Load image tiles and keep full image for reference ──
    def load_tiles(self):
        full_img = Image.open(IMAGE_PATH).resize((TILE * SIZE, TILE * SIZE))
        self.full_image = full_img                     # store for reference panel
        tiles = {}
        # Normal tiles
        for i in range(1, SIZE * SIZE):
            row, col = divmod(i - 1, SIZE)
            box = (col*TILE, row*TILE, (col+1)*TILE, (row+1)*TILE)
            tiles[i] = ImageTk.PhotoImage(full_img.crop(box))

        # Darkened versions for hint highlight
        self.hint_tiles = {}
        for i in range(1, SIZE * SIZE):
            row, col = divmod(i - 1, SIZE)
            box = (col*TILE, row*TILE, (col+1)*TILE, (row+1)*TILE)
            cropped = full_img.crop(box).convert("RGB")
            # Add orange tint for hint
            tinted = Image.blend(
                cropped,
                Image.new("RGB", cropped.size, (240, 160, 20)),
                alpha=0.45
            )
            self.hint_tiles[i] = ImageTk.PhotoImage(tinted)

        return tiles

    # ── Create the reference image panel (shows the completed puzzle) ──
    def create_reference_panel(self, parent):
        reference_frame = tk.Frame(parent, bg="#F5F5F0", relief="groove", bd=1)
        reference_frame.pack(side="right", padx=10, pady=10)

        # Label above the image
        tk.Label(
            reference_frame, text="⭐ Target Image ⭐",
            font=("Arial", 12, "bold"), bg="#F5F5F0", fg="#555"
        ).pack(pady=(0, 8))

        # Thumbnail of the full image
        thumb = self.full_image.resize((THUMB_SIZE, THUMB_SIZE), Image.Resampling.LANCZOS)
        self.ref_photo = ImageTk.PhotoImage(thumb)
        img_label = tk.Label(reference_frame, image=self.ref_photo, bg="#F5F5F0")
        img_label.pack()

        # Optional helper text
        tk.Label(
            reference_frame, text="Arrange the tiles\nto match this picture",
            font=("Arial", 10), bg="#F5F5F0", fg="#777"
        ).pack(pady=(8, 0))

    # ── Drawing ───────────────────────────────────────────────
    def draw_board(self):
        self.canvas.delete("all")
        for i, val in enumerate(self.state):
            row, col = divmod(i, SIZE)
            x = MARGIN + col * (TILE + GAP)
            y = MARGIN + row * (TILE + GAP)

            if val == 0:
                self.canvas.create_rectangle(
                    x, y, x+TILE, y+TILE,
                    fill="#D0D0CC", outline="", width=0
                )
            else:
                img_to_use = (
                    self.hint_tiles[val]
                    if i == self.hint_tile
                    else self.tiles[val]
                )
                self.canvas.create_image(x, y, anchor="nw", image=img_to_use)

    # ── Timer ─────────────────────────────────────────────────
    def update_timer(self):
        if self.timer_running:
            elapsed = int(time.time() - self.start_time)
            self.timer_label.config(text=f"Time: {elapsed}s")
        self.root.after(1000, self.update_timer)

    # ── User click ────────────────────────────────────────────
    def on_click(self, event):
        if self.ai_running:
            return

        col = (event.x - MARGIN) // (TILE + GAP)
        row = (event.y - MARGIN) // (TILE + GAP)

        if not (0 <= row < SIZE and 0 <= col < SIZE):
            return

        clicked_index = row * SIZE + col
        blank_index = self.state.index(0)

        blank_row, blank_col = divmod(blank_index, SIZE)
        click_row, click_col = divmod(clicked_index, SIZE)

        is_adjacent = (
            (abs(blank_row - click_row) == 1 and blank_col == click_col) or
            (abs(blank_col - click_col) == 1 and blank_row == click_row)
        )

        if is_adjacent:
            self.history.append(self.state[:])
            new_state = self.state[:]
            new_state[blank_index], new_state[clicked_index] = (
                new_state[clicked_index], new_state[blank_index]
            )
            self.state = new_state
            self.move_count += 1
            self.hint_tile = None
            self.move_label.config(text=f"Moves: {self.move_count}")
            self.draw_board()
            self.check_win()

    # ── Win check ─────────────────────────────────────────────
    def check_win(self):
        if self.puzzle.is_goal(self.state):
            self.timer_running = False
            elapsed = int(time.time() - self.start_time)
            self.info_label.config(
                text=f"🎉 You solved it! {self.move_count} moves in {elapsed}s!"
            )

    # ── Hint ──────────────────────────────────────────────────
    def show_hint(self):
        if self.ai_running:
            return
        solution = astar(self.puzzle, self.state)
        if solution and len(solution) > 0:
            next_state = solution[0]
            for idx in range(len(self.state)):
                if self.state[idx] != next_state[idx] and self.state[idx] != 0:
                    self.hint_tile = idx
                    break
            self.info_label.config(text="💡 Move the highlighted tile!")
            self.draw_board()
        else:
            self.info_label.config(text="Already at goal!")

    # ── AI Solve ──────────────────────────────────────────────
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
            self.root.after(350, self.animate, solution, step + 1)
        else:
            self.ai_running = False
            self.timer_running = False
            elapsed = int(time.time() - self.start_time)
            self.info_label.config(
                text=f"✅ AI solved it! {self.move_count} total moves in {elapsed}s."
            )

    # ── Undo ──────────────────────────────────────────────────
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
        self.puzzle.shuffle(40)
        self.state = self.puzzle.state[:]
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
    app = ImagePuzzleApp(root)
    root.mainloop()