import random
import time
import tkinter as tk
from tkinter import messagebox

# ----------------------------
# Config
# ----------------------------
DIFFICULTIES = {
    "Beginner (9x9, 10 mines)": (9, 9, 10),
    "Intermediate (16x16, 40 mines)": (16, 16, 40),
    "Expert (30x16, 99 mines)": (30, 16, 99),
}

NUMBER_COLORS = {
    1: "#1976D2",
    2: "#388E3C",
    3: "#D32F2F",
    4: "#7B1FA2",
    5: "#F57C00",
    6: "#00838F",
    7: "#455A64",
    8: "#5D4037",
}

# ----------------------------
# Game Logic
# ----------------------------
class Minesweeper:
    def __init__(self, root):
        self.root = root
        self.root.title("Minesweeper (Tkinter)")
        self.root.resizable(False, False)

        self.cell_size = 28  # px
        self.padding = 10

        # Top bar: difficulty, reset, timer, mines left
        top = tk.Frame(root, pady=6)
        top.pack()

        self.diff_var = tk.StringVar(value=list(DIFFICULTIES.keys())[0])
        tk.OptionMenu(top, self.diff_var, *DIFFICULTIES.keys(), command=lambda _: self.reset()).pack(side="left", padx=(0, 8))

        self.reset_btn = tk.Button(top, text="🙂 Reset", width=10, command=self.reset)
        self.reset_btn.pack(side="left", padx=8)

        self.mines_left_var = tk.StringVar(value="Mines: 0")
        tk.Label(top, textvariable=self.mines_left_var, width=10).pack(side="left", padx=8)

        self.timer_var = tk.StringVar(value="Time: 000")
        tk.Label(top, textvariable=self.timer_var, width=10).pack(side="left", padx=8)

        # Board frame
        self.board_frame = tk.Frame(root, padx=self.padding, pady=self.padding, bg="#dcdcdc")
        self.board_frame.pack()

        # Internal state
        self.rows = 0
        self.cols = 0
        self.mines = 0
        self.first_click = True
        self.board = []        # 2D: -1 for mine, else 0-8 neighbors
        self.buttons = []      # 2D: references to tk.Buttons
        self.revealed = set()  # set of (r, c)
        self.flags = set()     # set of (r, c)
        self.game_over = False

        # Timer
        self.start_time = None
        self.timer_after_id = None

        self.reset()

    # ---------- Setup & Reset ----------
    def reset(self):
        # Clear timer
        if self.timer_after_id:
            self.root.after_cancel(self.timer_after_id)
            self.timer_after_id = None
        self.timer_var.set("Time: 000")
        self.start_time = None

        # GUI board cleanup
        for w in self.board_frame.winfo_children():
            w.destroy()

        # State
        label = self.diff_var.get()
        self.cols, self.rows, self.mines = DIFFICULTIES[label]
        self.first_click = True
        self.game_over = False
        self.revealed.clear()
        self.flags.clear()

        self.mines_left_var.set(f"Mines: {self.mines}")

        # Prepare empty board (no mines until first click)
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

        # Create buttons
        self.buttons = []
        for r in range(self.rows):
            row_widgets = []
            for c in range(self.cols):
                b = tk.Button(
                    self.board_frame,
                    width=2,
                    height=1,
                    font=("Segoe UI", 12, "bold"),
                    relief="raised",
                )
                b.grid(row=r, column=c, padx=1, pady=1)
                b.bind("<Button-1>", lambda e, rr=r, cc=c: self.on_left_click(rr, cc))
                b.bind("<Button-3>", lambda e, rr=r, cc=c: self.on_right_click(rr, cc))
                # macOS uses Control-Click as right click sometimes
                b.bind("<Control-Button-1>", lambda e, rr=r, cc=c: self.on_right_click(rr, cc))
                row_widgets.append(b)
            self.buttons.append(row_widgets)

        # Resize window to fit nicely
        total_w = self.cols * (self.cell_size // 2)  # buttons are text sized; keep compact
        self.root.geometry(f"+200+100")  # just position

        self.reset_btn.config(text="🙂 Reset")

    # ---------- Timer ----------
    def start_timer(self):
        if self.start_time is None:
            self.start_time = time.time()
            self.tick_timer()

    def tick_timer(self):
        if self.game_over or self.start_time is None:
            return
        elapsed = int(time.time() - self.start_time)
        self.timer_var.set(f"Time: {elapsed:03d}")
        self.timer_after_id = self.root.after(500, self.tick_timer)

    # ---------- Click Handlers ----------
    def on_left_click(self, r, c):
        if self.game_over:
            return
        if (r, c) in self.flags:
            return  # don't reveal flagged cells

        if self.first_click:
            self.place_mines_safe_first_click(r, c)
            self.compute_numbers()
            self.first_click = False
            self.start_timer()

        val = self.board[r][c]
        if val == -1:
            self.reveal_mines(blown=(r, c))
            self.lose()
            return

        self.flood_reveal(r, c)
        self.check_win()

    def on_right_click(self, r, c):
        if self.game_over:
            return
        if (r, c) in self.revealed:
            return

        b = self.buttons[r][c]
        if (r, c) in self.flags:
            self.flags.remove((r, c))
            b.config(text="", relief="raised")
        else:
            self.flags.add((r, c))
            b.config(text="🚩", relief="raised")

        self.mines_left_var.set(f"Mines: {max(self.mines - len(self.flags), 0)}")
        self.check_win()

    # ---------- Mine Placement & Numbers ----------
    def neighbors(self, r, c):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                rr, cc = r + dr, c + dc
                if 0 <= rr < self.rows and 0 <= cc < self.cols:
                    yield rr, cc

    def place_mines_safe_first_click(self, r0, c0):
        # Avoid the first clicked cell and its neighbors
        forbidden = {(r0, c0), *self.neighbors(r0, c0)}
        all_cells = [(r, c) for r in range(self.rows) for c in range(self.cols) if (r, c) not in forbidden]
        random.shuffle(all_cells)
        mines_to_place = self.mines
        for r, c in all_cells[:mines_to_place]:
            self.board[r][c] = -1

        # Edge case: if board is too small (shouldn't happen with provided difficulties)
        # but guard anyway:
        actual = sum(1 for r in range(self.rows) for c in range(self.cols) if self.board[r][c] == -1)
        if actual < self.mines:
            raise RuntimeError("Not enough space to place mines. Try a bigger board.")

    def compute_numbers(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1:
                    continue
                count = sum(1 for rr, cc in self.neighbors(r, c) if self.board[rr][cc] == -1)
                self.board[r][c] = count

    # ---------- Reveal / Flood ----------
    def flood_reveal(self, r, c):
        # BFS flood for zeroes
        stack = [(r, c)]
        while stack:
            rr, cc = stack.pop()
            if (rr, cc) in self.revealed:
                continue
            if (rr, cc) in self.flags:
                continue  # do not auto-reveal flagged cells
            self.revealed.add((rr, cc))
            self.render_cell(rr, cc)
            if self.board[rr][cc] == 0:
                for nrr, ncc in self.neighbors(rr, cc):
                    if (nrr, ncc) not in self.revealed:
                        stack.append((nrr, ncc))

    def render_cell(self, r, c):
        b = self.buttons[r][c]
        val = self.board[r][c]
        b.config(relief="sunken", state="disabled", disabledforeground="black", bg="#e6e6e6")
        if val == 0:
            b.config(text="")
        elif 1 <= val <= 8:
            color = NUMBER_COLORS.get(val, "black")
            b.config(text=str(val), fg=color)
        elif val == -1:
            b.config(text="💣", fg="#000")

    def reveal_mines(self, blown=None):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1:
                    if (r, c) in self.flags:
                        # Show correctly flagged mine as a flag
                        self.buttons[r][c].config(text="🚩", relief="sunken", state="disabled", bg="#e6e6e6")
                    else:
                        self.buttons[r][c].config(text="💣", relief="sunken", state="disabled", bg="#e6e6e6")
        if blown is not None:
            br, bc = blown
            self.buttons[br][bc].config(bg="#ffbdbd")  # highlight the mine that ended the game

    # ---------- End Conditions ----------
    def check_win(self):
        if self.game_over:
            return
        total_cells = self.rows * self.cols
        if len(self.revealed) == total_cells - self.mines:
            self.win()

    def win(self):
        self.game_over = True
        self.reset_btn.config(text="😎 You Win!")
        # Auto-flag remaining
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1 and (r, c) not in self.flags:
                    self.flags.add((r, c))
                    self.buttons[r][c].config(text="🚩", relief="raised")
        self.mines_left_var.set("Mines: 0")
        if self.timer_after_id:
            self.root.after_cancel(self.timer_after_id)
            self.timer_after_id = None

    def lose(self):
        self.game_over = True
        self.reset_btn.config(text="☹️ Try Again")
        self.reveal_mines()
        if self.timer_after_id:
            self.root.after_cancel(self.timer_after_id)
            self.timer_after_id = None
        # Optional popup
        self.root.after(50, lambda: messagebox.showinfo("Game Over", "Boom! You hit a mine."))


# ----------------------------
# Entrypoint
# ----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = Minesweeper(root)
    root.mainloop()
