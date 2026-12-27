"""Human vs AI Connect Four window."""
import csv
import os
import tkinter as tk
from tkinter import ttk

from game import Board, HEURISTICS, ROWS, COLS, best_move, winning_cells

S = 78
COLORS = {"Human": "#ef4444", "AI": "#facc15", "empty": "#f8fafc"}

root = tk.Tk()
root.title("Connect Four")
root.configure(bg="#08111f")
root.resizable(False, False)
root.option_add("*TCombobox*Listbox.background", "#1e293b")
root.option_add("*TCombobox*Listbox.foreground", "white")

style = ttk.Style(root)
style.theme_use("clam")
style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"),
                foreground="white", background="#2563eb",
                borderwidth=0, padding=(12, 8), relief="flat")
style.map("Accent.TButton", background=[("active", "#3b82f6")])
style.configure("Dark.TButton", font=("Segoe UI", 10),
                foreground="#dbeafe", background="#1e293b",
                borderwidth=1, bordercolor="#334155", padding=(12, 8),
                relief="flat")
style.map("Dark.TButton", background=[("active", "#334155")])
style.configure("Dark.TSpinbox", fieldbackground="#1e293b",
                foreground="white", borderwidth=0)

name = tk.StringVar(value="Hybrid")
human_first = tk.BooleanVar(value=True)
human_name = tk.StringVar(value="You")
depth = tk.IntVar(value=4)
bd = Board()
game = {}
score = {"Human": 0, "AI": 0, "Draw": 0}

top = tk.Frame(root, bg="#0b1628", padx=18, pady=14)
top.pack(fill="x")
brand = tk.Frame(top, bg="#0b1628")
brand.pack(side="left")
tk.Label(brand, text="CONNECT", bg="#0b1628", fg="#60a5fa",
         font=("Segoe UI", 9, "bold")).pack(anchor="w")
tk.Label(brand, text="FOUR", bg="#0b1628", fg="white",
         font=("Segoe UI", 22, "bold")).pack(anchor="w")

controls = tk.Frame(top, bg="#0f172a")
controls.pack(side="right")
tk.Label(controls, text="Player", bg="#0f172a", fg="#cbd5e1").pack(side="left", padx=(4, 6))
human_entry = tk.Entry(controls, textvariable=human_name, width=10,
                       bg="#1e293b", fg="white", insertbackground="white",
                       relief="flat", font=("Segoe UI", 10), justify="center")
human_entry.pack(side="left", ipady=5, padx=(0, 8))
tk.Label(controls, text="AI", bg="#0f172a", fg="#cbd5e1").pack(side="left", padx=4)
ttk.OptionMenu(controls, name, name.get(), *HEURISTICS).pack(side="left")
tk.Checkbutton(controls, text="Human first", variable=human_first,
               bg="#0f172a", fg="white", selectcolor="#1e293b",
               activebackground="#0f172a", activeforeground="white").pack(side="left", padx=8)
tk.Label(controls, text="Depth", bg="#0f172a", fg="#cbd5e1").pack(side="left")
ttk.Spinbox(controls, from_=2, to=6, increment=2, width=4, textvariable=depth).pack(side="left", padx=10)

body = tk.Frame(root, bg="#08111f", padx=18, pady=14)
body.pack(fill="both", expand=True)

board_frame = tk.Frame(body, bg="#0f172a")
board_frame.pack(side="left")

player_strip = tk.Frame(board_frame, bg="#0f172a", pady=6)
player_strip.pack(fill="x")
human_card = tk.Frame(player_strip, bg="#111d31", padx=10, pady=7,
                      highlightthickness=1, highlightbackground="#7f1d1d")
human_card.pack(side="left", expand=True, fill="x", padx=(0, 4))
human_card_dot = tk.Label(human_card, text="\u25cf", bg="#111d31", fg="#ef4444",
                          font=("Segoe UI", 14))
human_card_dot.pack(side="left", padx=(0, 8))
human_card_label = tk.Label(human_card, text=human_name.get(), bg="#111d31",
                            fg="white", font=("Segoe UI", 11, "bold"))
human_card_label.pack(side="left")

ai_card = tk.Frame(player_strip, bg="#111d31", padx=10, pady=7,
                   highlightthickness=1, highlightbackground="#854d0e")
ai_card.pack(side="right", expand=True, fill="x", padx=(4, 0))
tk.Label(ai_card, text="\u25cf", bg="#111d31", fg="#facc15",
         font=("Segoe UI", 14)).pack(side="left", padx=(0, 8))
tk.Label(ai_card, text="AI", bg="#111d31", fg="white",
         font=("Segoe UI", 11, "bold")).pack(side="left")

cv = tk.Canvas(board_frame, width=COLS*S, height=ROWS*S,
               bg="#2563eb", highlightthickness=2,
               highlightbackground="#60a5fa")
cv.pack()

column_frame = tk.Frame(board_frame, bg="#0f172a")
column_frame.pack(fill="x", pady=(5, 0))
for column in range(COLS):
    tk.Label(column_frame, text=str(column + 1), width=6,
             bg="#0f172a", fg="#93c5fd",
             font=("Segoe UI", 8, "bold")).pack(side="left")

side = tk.Frame(body, bg="#08111f", width=210, padx=16)
side.pack(side="left", fill="y")
status_card = tk.Frame(side, bg="#111d31", padx=12, pady=10,
                       highlightthickness=1, highlightbackground="#1e3a5f")
status_card.pack(fill="x", pady=(0, 12))
status = tk.Label(status_card, text="Your turn", bg="#111d31", fg="white",
                  font=("Segoe UI", 14, "bold"), wraplength=180, justify="left")
status.pack(anchor="w")

tk.Label(side, text="MATCH SCORE", bg="#08111f", fg="#94a3b8",
         font=("Segoe UI", 10, "bold")).pack(anchor="w")
score_labels = {}
score_name_labels = {}
for label in ("Human", "AI", "Draw"):
    row = tk.Frame(side, bg="#111d31", padx=10, pady=7,
                   highlightthickness=1, highlightbackground="#1e293b")
    row.pack(fill="x", pady=2)
    dot = "#ef4444" if label == "Human" else "#facc15" if label == "AI" else "#94a3b8"
    tk.Label(row, text="\u25cf", bg="#111d31", fg=dot,
             font=("Segoe UI", 11)).pack(side="left", padx=(0, 7))
    display_label = human_name.get() if label == "Human" else label
    score_name_labels[label] = tk.Label(row, text=display_label, bg="#111d31", fg="#cbd5e1",
                                        width=7, anchor="w")
    score_name_labels[label].pack(side="left")
    score_labels[label] = tk.Label(row, text="0", bg="#111d31", fg="white",
                                   font=("Segoe UI", 14, "bold"))
    score_labels[label].pack(side="right")

tk.Label(side, text="MOVE HISTORY", bg="#08111f", fg="#94a3b8",
         font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 4))
history_card = tk.Frame(side, bg="#111d31", padx=10, pady=8,
                        highlightthickness=1, highlightbackground="#1e293b")
history_card.pack(fill="x")
move_label = tk.Label(history_card, text="No moves", bg="#111d31", fg="#cbd5e1",
                      height=3, wraplength=170, justify="left")
move_label.pack(anchor="w")

tk.Label(side, text="Press 1-7 to play", bg="#08111f", fg="#64748b",
         font=("Segoe UI", 9)).pack(anchor="w", pady=(7, 0))

buttons = tk.Frame(side, bg="#0f172a")
buttons.pack(fill="x", pady=18)
undo_button = ttk.Button(buttons, text="Undo move", style="Dark.TButton")
undo_button.pack(fill="x", pady=2)
new_button = ttk.Button(buttons, text="New game", style="Accent.TButton")
new_button.pack(fill="x", pady=2)

hover_column = {"value": None}

def update_score():
    for label, value in score.items():
        score_labels[label].config(text=str(value))

def update_human_name(*args):
    display_name = human_name.get().strip() or "You"
    human_card_label.config(text=display_name)
    score_name_labels["Human"].config(text=display_name)

human_name.trace_add("write", update_human_name)

def draw():
    cv.delete("all")
    if game:
        human_is_turn = bd.turn == game.get("seat") and not game.get("over")
        ai_is_turn = bd.turn != game.get("seat") and not game.get("over")
        human_card.config(highlightbackground="#ef4444" if human_is_turn else "#7f1d1d",
                          highlightthickness=2 if human_is_turn else 1)
        ai_card.config(highlightbackground="#facc15" if ai_is_turn else "#854d0e",
                       highlightthickness=2 if ai_is_turn else 1)
    winning = set()
    if bd.last_player_won():
        winning = winning_cells(bd.p[1 - bd.turn])

    for c in range(COLS):
        for r in range(ROWS):
            b = 1 << (c*7 + r)
            if bd.p[0] & b:
                fill = COLORS["Human"]
            elif bd.p[1] & b:
                fill = COLORS["AI"]
            else:
                fill = COLORS["empty"]
            x, y = c*S, (ROWS-1-r)*S
            outline = "#fef08a" if b in winning else "#bfdbfe"
            cv.create_oval(x+9, y+10, x+S-5, y+S-4,
                           fill="#1e40af", outline="")
            cv.create_oval(x+7, y+7, x+S-7, y+S-7,
                           fill=fill, outline=outline,
                           width=3 if b in winning else 1)
            if bd.moves:
                last = bd.moves[-1]
                last_row = bd.height[last] - 1
                if c == last and r == last_row:
                    cv.create_oval(x+11, y+11, x+S-11, y+S-11,
                                   fill="", outline="white", width=2)

    if hover_column["value"] is not None and not game.get("over") and bd.turn == game.get("seat"):
        c = hover_column["value"]
        if c in bd.legal():
            r = bd.height[c]
            x, y = c*S, (ROWS-1-r)*S
            cv.create_oval(x+13, y+13, x+S-13, y+S-13,
                           fill="#fecaca", stipple="gray50",
                           outline="#ffffff", width=2)

    if bd.moves:
        text = "  ".join(str(c+1) for c in bd.moves)
        move_label.config(text=text if len(text) < 55 else text[-55:])
    else:
        move_label.config(text="No moves")

def finished():
    if bd.last_player_won():
        result = "Human" if 1 - bd.turn == game["seat"] else "AI"
    elif len(bd.moves) == ROWS*COLS:
        result = "Draw"
    else:
        return False
    game["over"] = True
    score[result] += 1
    update_score()
    display_result = human_name.get().strip() or "You" if result == "Human" else result
    status.config(text=f"Game over - {display_result} wins!" if result != "Draw" else "Game over - Draw")
    history_path = os.path.join(os.path.dirname(__file__), "human_games.csv")
    write_header = not os.path.exists(history_path) or os.path.getsize(history_path) == 0
    with open(history_path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["ai", "depth", "seat", "result", "moves"])
        writer.writerow([game["ai"], game["depth"], game["seat"] + 1,
                         result, len(bd.moves)])
    draw()
    return True

def ai_turn(g):
    if g is not game:
        return
    bd.play(best_move(bd, HEURISTICS[g["ai"]], g["depth"]))
    draw()
    if not finished():
        status.config(text=f"{human_name.get().strip() or 'You'}, your turn")

def click(e):
    c = e.x // S
    if game.get("over") or bd.turn != game.get("seat") or c not in bd.legal():
        return
    bd.play(c)
    draw()
    if not finished():
        status.config(text="AI is thinking...")
        root.after(300, ai_turn, game)

def hover(e):
    hover_column["value"] = e.x // S
    draw()

def leave(e):
    hover_column["value"] = None
    draw()

def undo():
    if not bd.moves:
        return
    moves_to_remove = 1
    if not game.get("over") and bd.turn == game["seat"]:
        moves_to_remove = 2
    for _ in range(min(moves_to_remove, len(bd.moves))):
        bd.undo()
    game["over"] = False
    status.config(text=f"{human_name.get().strip() or 'You'}, your turn")
    draw()

def new_game():
    global bd, game
    bd = Board()
    game = {"seat": 0 if human_first.get() else 1, "ai": name.get(),
            "depth": depth.get(), "over": False}
    hover_column["value"] = None
    draw()
    status.config(text=f"{human_name.get().strip() or 'You'} plays {'red' if game['seat'] == 0 else 'yellow'}")
    if game["seat"] == 1:
        status.config(text="AI is thinking...")
        root.after(300, ai_turn, game)

undo_button.config(command=undo)
new_button.config(command=new_game)
cv.bind("<Button-1>", click)
cv.bind("<Motion>", hover)
cv.bind("<Leave>", leave)
cv.bind("<Key>", lambda e: click_column(int(e.char)-1) if e.char.isdigit() else None)
cv.focus_set()

def click_column(c):
    if c not in range(COLS):
        return
    click(type("Event", (), {"x": c*S + S//2})())

for key in range(1, 8):
    root.bind(str(key), lambda e, c=key-1: click_column(c))
new_game()
root.mainloop()
