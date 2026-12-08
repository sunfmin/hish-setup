# Prints the touch-button part of /root/.tmux.conf (install.sh appends it to tmux.base.conf).
# HiSH's own key row can't be customized, so the status bar carries buttons instead:
#   row 0: [▼ 收起 / ▲ 展开], [↑ 上翻] [↓ 下翻], then one button per window (tap to switch)
#   row 2: group tabs; row 4: the chosen group's buttons; rows 1 and 3 are blank spacers,
#   so a finger meant for one row doesn't land on the next. Collapsed, only row 0 shows.
# Buttons are padded and spaced for fingers; a group is one row of at most 83 columns.
# A tap arrives as MouseDown1Status with the range of what was tapped.


def keys(*k):
    return "send-keys " + " ".join(k)


def text(s, enter=True):
    quoted = '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$") + '"'
    return f"send-keys -l {quoted}" + (" ; send-keys Enter" if enter else "")


GROUPS = [
    ("tmux", [("＋窗口", "new-window"), ("左右分", "split-window -h"), ("上下分", "split-window -v"),
              ("换窗格", "select-pane -t :.+"), ("放大", "resize-pane -Z"), ("翻历史", "copy-mode"),
              ("关闭", "kill-pane")]),
    ("Ctrl", [(f"^{c}", keys(f"C-{c.lower()}")) for c in "CDLRZAEUW"]),
    ("符号", [(c, text(c, enter=False)) for c in "|~`<>$&*;'\""]),
    ("agy", [("agy", text("agy")), ("agy -c", text("agy -c")), ("模式", keys("BTab")),
             ("打断", keys("Escape")), ("细节", keys("C-o")), ("换行", keys("C-j"))]),
    ("/命令", [(c, text(c)) for c in ("/model", "/compact", "/diff", "/clear", "/resume", "/usage")]),
    ("命令", [(c, text(c)) for c in ("ls -la", "cd ..", "cd ~", "clear", "git status", "git diff", "exit")]),
]
DEFAULT_GROUP = "agy"
PAD, GAP, WIDTH = "  ", "  ", 83   # 83 columns: HiSH's terminal on the MatePad Mini


def width(s):
    return sum(2 if ord(ch) > 0x2E80 else 1 for ch in s)


def esc(s):  # literal text inside a double-quoted tmux format
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("#", "##").replace("$", "\\$")


SELECTED = "bg=black,fg=white,bold"


def styles(style):  # one #[] per attribute: no commas, so it also works inside #{W:a,b}
    return "".join(f"#[{a}]" for a in style.split(","))


def button(rid, label, style="reverse", raw=False, rng="user", pad=PAD):  # raw: label is a format
    return (f"#[range={rng}|{rid}]{styles(style)}{pad}{label if raw else esc(label)}{pad}"
            f"{styles('none,fg=default,bg=default')}#[norange]")


actions = []  # (range id, tmux command)
for g, (_, buttons) in enumerate(GROUPS):
    for b, (label, cmd) in enumerate(buttons):
        actions.append((f"g{g}b{b}", cmd))
    row = sum(width(PAD + label + PAD) for label, _ in buttons) + width(GAP) * (len(buttons) - 1)
    assert row <= WIDTH, f"group {GROUPS[g][0]} is {row} columns wide"


def tabs_row(selected):
    cells = [button(f"tab{g}", name, SELECTED if g == selected else "reverse")
             for g, (name, _) in enumerate(GROUPS)]
    return "#[align=left]" + GAP.join(cells)


def buttons_row(g):
    return "#[align=left]" + GAP.join(button(f"g{g}b{b}", label) for b, (label, _) in enumerate(GROUPS[g][1]))


def show(g):  # tmux commands that make group g the visible one
    return f'set -g status-format[2] "{tabs_row(g)}" ; set -g status-format[4] "{buttons_row(g)}"'


default = next(g for g, (name, _) in enumerate(GROUPS) if name == DEFAULT_GROUP)
toggle = button("toggle", "#{?#{==:#{status},on},▲ 展开,▼ 收起}", raw=True)
# HiSH passes taps to the terminal but not swipes, so history is paged by buttons and PgUp/PgDn:
# tmux's copy mode (left at the bottom, -e) unless the program runs full screen and pages itself.
PAGE_UP = ("if -F '#{alternate_on}' { send-keys PPage } { if -F '#{pane_in_mode}' { send -X page-up } "
           "{ if -F '#{history_size}' { copy-mode -eu } { display-message '这个窗口上面没有更早的输出' } } }")
PAGE_DOWN = "if -F '#{pane_in_mode}' { send -X page-down } { send-keys NPage }"
paging = button("pgup", "↑ 上翻") + GAP + button("pgdn", "↓ 下翻")
# Status rows never wrap and tmux's own list mode cuts the current window in half on a row this
# narrow, so row 0 shows SHOWN windows around the current one (window indices are kept contiguous by
# renumber-windows): the current one and its neighbours, or the first / last SHOWN at either end.
# < / > step to the previous / next window; they read « / » while windows are hidden on that side.
SHOWN = 3
A, N, I = "#{active_window_index}", "#{session_windows}", "#{window_index}"
near = f"#{{e|<=:#{{e|*:#{{e|-:{I},{A}}},#{{e|-:{I},{A}}}}},1}}"     # (I-A)^2 <= 1
at_start = f"#{{&&:#{{==:{A},0}},#{{e|<:{I},{SHOWN}}}}}"
at_end = f"#{{&&:#{{==:{A},#{{e|-:{N},1}}}},#{{e|>=:{I},#{{e|-:{N},{SHOWN}}}}}}}"
visible = f"#{{||:{near},#{{||:{at_start},{at_end}}}}}"
more = f"#{{e|>:{N},{SHOWN}}}"
hidden_left = f"#{{&&:{more},#{{e|>=:{A},2}}}}"
hidden_right = (f"#{{&&:{more},#{{||:#{{==:{A},0}},"
                f"#{{&&:#{{e|>=:{A},1}},#{{e|<:#{{e|+:{A},2}},{N}}}}}}}}}")
label = "#I:#{=5:window_name}"
window = button(I, label, raw=True, rng="window", pad=" ")
current = button(I, label, SELECTED, raw=True, rng="window", pad=" ")
windows = f"#{{W:#{{?{visible},{window}{GAP},}},#{{?{visible},{current}{GAP},}}}}"
row0 = (f"#[align=left]{toggle}{GAP}{paging}{GAP}"
        f"{button('wprev', f'#{{?{hidden_left},«,<}}', raw=True)}{GAP}{windows}"
        f"#[align=right]{button('wnext', f'#{{?{hidden_right},»,>}}', raw=True)}")
print(f"""
# Touch buttons, generated by gen-tmux-touch.py (edit that, not this).
set -g status 5
set -g status-format[0] "{row0}"
bind -n PPage {PAGE_UP}
set -g status-format[1] ""
set -g status-format[3] ""
{show(default)}""")

actions += [("wprev", "previous-window"), ("wnext", "next-window")]
chain = "select-window -t ="
for rid, cmd in reversed(actions):
    chain = f"if -F '#{{==:#{{mouse_status_range}},{rid}}}' {{ {cmd} }} {{ {chain} }}"
for g in reversed(range(len(GROUPS))):
    chain = f"if -F '#{{==:#{{mouse_status_range}},tab{g}}}' {{ {show(g)} }} {{ {chain} }}"
chain = (f"if -F '#{{==:#{{mouse_status_range}},pgup}}' {{ {PAGE_UP} }} {{ "
         f"if -F '#{{==:#{{mouse_status_range}},pgdn}}' {{ {PAGE_DOWN} }} {{ {chain} }} }}")
chain = ("if -F '#{==:#{mouse_status_range},toggle}' "
         "{ if -F '#{==:#{status},on}' { set -g status 5 } { set -g status on } } { " + chain + " }")
print("bind -n MouseDown1Status " + chain)
