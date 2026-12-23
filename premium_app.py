"""Premium UI. Keep cyber_dashboard.py in the same folder. Run: python premium_app.py"""
import math, time
import tkinter as tk
from tkinter import ttk
import psutil
from cyber_dashboard import App, T, scan_vuln, scan_activity

T.update({
 "set": ("Settings", "அமைப்புகள்"), "auto": ("Auto monitor (every 30 s)", "தானியங்கிக் கண்காணிப்பு (30 வினாடி)"),
 "on": ("ON", "இயக்கம்"), "off": ("OFF", "நிறுத்தம்"), "sev": ("Severity", "தீவிரம்"),
 "find": ("Finding", "கண்டறிதல்"), "det": ("Details", "விவரங்கள்"), "alerts": ("Live alerts", "நேரடி எச்சரிக்கைகள்"),
 "graph": ("CPU / RAM history", "CPU / RAM வரலாறு"), "brand2": ("SECURITY CENTER", "பாதுகாப்பு மையம்"),
 "hello": ("Hello! Ask me about threats, or type 'explain alerts'.", "வணக்கம்! அச்சுறுத்தல்கள் பற்றிக் கேளுங்கள், அல்லது 'அச்சுறுத்தல் விளக்கு' என்று தட்டச்சு செய்யுங்கள்."),
})
# background, card, text, muted, line, accent
DARK = ("#070b16", "#111a2e", "#e6f1ff", "#7f8ea8", "#22304d", "#00d4ff")
LIGHT = ("#eef2f9", "#ffffff", "#0f172a", "#64748b", "#d7deea", "#2563eb")
SEV = {"High": "#ff4d6d", "Medium": "#f59e0b", "Low": "#22c55e", "Info": "#38bdf8"}
PAGES = (("dash", "◈"), ("vuln", "⛨"), ("url", "⚯"), ("act", "∿"), ("file", "▤"), ("chat", "✦"), ("set", "⚙"))
FONT = "Nirmala UI"

class Premium(App):
    def __init__(self):
        self.page, self.hist, self.auto = "dash", [], False
        super().__init__()
        self.geometry("1150x720"); self.minsize(1000, 680)
        self.monitor()

    def button(self, parent, text, cmd, solid=True):
        bg, card, fg, _, line, acc = self.c
        base, hover = (acc, fg) if solid else (card, line)
        b = tk.Button(parent, text=text, command=cmd, bg=base, fg=bg if solid else fg, activebackground=hover,
                      activeforeground=card if solid else fg, relief="flat", bd=0, padx=16, pady=8,
                      cursor="hand2", font=(FONT, 10, "bold"))
        b.bind("<Enter>", lambda _: b.config(bg=hover))
        b.bind("<Leave>", lambda _: b.config(bg=base))
        return b

    def build(self, tab=0):
        for w in self.winfo_children(): w.destroy()
        self.c = DARK if self.dark else LIGHT
        bg, card, fg, mute, line, acc = self.c
        self.configure(bg=bg); self.title(self.t("title"))
        s = ttk.Style(self); s.theme_use("clam")
        s.configure("Treeview", background=card, fieldbackground=card, foreground=fg, rowheight=30, borderwidth=0, font=(FONT, 10))
        s.configure("Treeview.Heading", background=line, foreground=fg, relief="flat", font=(FONT, 10, "bold"))
        s.map("Treeview", background=[("selected", line)])
        s.configure("Horizontal.TProgressbar", background=acc, troughcolor=line, borderwidth=0)

        side = tk.Frame(self, bg=card, width=220); side.pack(side="left", fill="y"); side.pack_propagate(False)
        tk.Label(side, text="⬢ CyberGuard", bg=card, fg=acc, font=(FONT, 17, "bold")).pack(pady=(22, 0))
        tk.Label(side, text=self.t("brand2"), bg=card, fg=mute, font=(FONT, 8)).pack(pady=(0, 20))
        for key, icon in PAGES:
            b = self.button(side, f"{icon}   {self.t(key)}", lambda k=key: self.show(k), key == self.page)
            b.config(anchor="w"); b.pack(fill="x", padx=12, pady=3)

        main = tk.Frame(self, bg=bg); main.pack(side="left", fill="both", expand=True, padx=18, pady=14)
        head = tk.Frame(main, bg=bg); head.pack(fill="x")
        tk.Label(head, text=self.t(self.page), bg=bg, fg=fg, font=(FONT, 20, "bold")).pack(side="left")
        self.status = tk.Label(head, bg=card, padx=14, pady=6, font=(FONT, 11, "bold")); self.status.pack(side="right")
        self.accent = tk.Frame(main, bg=acc, height=3, width=10); self.accent.pack(anchor="w", pady=(6, 12))
        self.slide(10)
        body = tk.Frame(main, bg=bg); body.pack(fill="both", expand=True)
        self.tree = self.log = self.bar = self.cv = None
        p = self.page

        if p == "dash":
            self.cv = tk.Canvas(body, bg=bg, highlightthickness=0); self.cv.pack(fill="both", expand=True)
        elif p == "set":
            for text, cmd in ((self.t("lang"), self.toggle_lang), (self.t("theme"), self.toggle_theme),
                              (f"{self.t('auto')}: {self.t('on' if self.auto else 'off')}", self.toggle_auto),
                              (self.t("report"), self.save)):
                self.button(body, text, cmd, False).pack(fill="x", pady=6, ipady=8)
        elif p == "chat":
            row = tk.Frame(body, bg=bg); row.pack(side="bottom", fill="x", pady=(10, 0))
            self.entry(row, "send", self.ask)
            self.log = tk.Text(body, bg=card, fg=fg, relief="flat", wrap="word", padx=14, pady=14, font=(FONT, 11))
            self.log.pack(fill="both", expand=True)
            self.log.tag_config("me", justify="right", background=acc, foreground=bg, lmargin1=200, spacing1=10, spacing3=6)
            self.log.tag_config("bot", background=line, rmargin=160, spacing1=10, spacing3=6)
        else:
            row = tk.Frame(body, bg=bg); row.pack(fill="x", pady=(0, 10))
            if p == "url": self.entry(row, "check", self.url)
            elif p == "file": self.button(row, self.t("folder"), self.pick).pack(side="left")
            else:
                fn = scan_vuln if p == "vuln" else scan_activity
                self.button(row, self.t("scan"), lambda: self.start(p, fn)).pack(side="left")
            self.bar = ttk.Progressbar(body, mode="indeterminate"); self.bar.pack(fill="x", pady=(0, 8))
            self.detail = tk.Label(body, bg=card, fg=fg, anchor="w", justify="left", wraplength=820, padx=12, pady=10)
            self.detail.pack(side="bottom", fill="x", pady=(8, 0))
            self.tree = ttk.Treeview(body, columns=("sev", "find", "det"), show="headings")
            for col, width in (("sev", 100), ("find", 320), ("det", 420)):
                self.tree.heading(col, text=self.t(col)); self.tree.column(col, width=width, stretch=col == "det")
            for name, color in SEV.items(): self.tree.tag_configure(name, foreground=color)
            self.tree.bind("<<TreeviewSelect>>", lambda _: self.tree.selection() and self.detail.config(
                text=" — ".join(map(str, self.tree.item(self.tree.selection()[0], "values")))))
            self.tree.pack(fill="both", expand=True)
        self.render()

    def entry(self, row, label, action):
        _, card, fg, _, line, acc = self.c
        e = tk.Entry(row, bg=card, fg=fg, insertbackground=fg, relief="flat", font=(FONT, 12),
                     highlightthickness=2, highlightbackground=line, highlightcolor=acc)
        e.pack(side="left", fill="x", expand=True, ipady=8)
        e.bind("<Return>", lambda _: action(e))
        self.button(row, self.t(label), lambda: action(e)).pack(side="left", padx=(10, 0))
        e.focus_set()

    def slide(self, width):
        bar = self.accent
        if bar.winfo_exists() and width < 260:
            bar.config(width=width); self.after(15, self.slide, width + 18)

    def show(self, page):
        self.page = page; self.build()

    def toggle_lang(self):
        self.lang = 1 - self.lang; self.build()

    def toggle_theme(self):
        self.dark = not self.dark; self.build()

    def toggle_auto(self):
        self.auto = not self.auto; self.build()

    def monitor(self):
        if self.auto: self.start("act", scan_activity)
        self.after(30000, self.monitor)

    def render(self):
        level = self.level()
        self.status.config(text=f"● {self.t('level')}: {self.t(level)}", fg=SEV.get(level, self.c[3]))
        if self.log:
            self.log.config(state="normal"); self.log.delete("1.0", "end")
            self.log.insert("end", self.t("hello") + "\n", "bot")
            for item in self.chat:
                q, a = item[2:].split("\n", 1)
                self.log.insert("end", q + "  \n", "me"); self.log.insert("end", a + "\n", "bot")
            self.log.config(state="disabled"); self.log.see("end")
        if self.tree:
            self.tree.delete(*self.tree.get_children())
            for sev, key, info in self.results.get(self.page, []):
                self.tree.insert("", "end", values=(self.t(sev), self.t(key), info), tags=(sev,))
            busy = self.page in self.busy
            self.detail.config(text=self.t("busy") if busy else "")
            self.bar.start(12) if busy else self.bar.stop()

    def poll(self):
        while not self.q.empty():
            k, res = self.q.get(); self.results[k] = res; self.busy.discard(k); self.render()
        self.after(300, self.poll)

    def animate(self):
        if self.frame % 20 == 0:
            self.cpu = psutil.cpu_percent()
            self.hist = (self.hist + [(self.cpu, psutil.virtual_memory().percent)])[-60:]
        self.frame += 1
        if self.cv: self.draw()
        self.after(50, self.animate)

    def draw(self):
        c, (bg, card, fg, mute, line, acc) = self.cv, self.c
        c.delete("all")
        W, H = max(c.winfo_width(), 700), max(c.winfo_height(), 520)
        def text(x, y, s, size=10, color=fg, anchor="center"):
            c.create_text(x, y, text=s, fill=color, anchor=anchor, font=(FONT, size, "bold"))
        def panel(x1, y1, x2, y2, glow=line):
            c.create_rectangle(x1, y1, x2, y2, fill=card, outline=line)
            c.create_line(x1, y1, x2, y1, fill=glow, width=3)
        found = [f for r in self.results.values() for f in r]
        counts = [sum(f[0] == s for f in found) for s in SEV]
        score = (min(100, 60 + 10 * counts[0]) if counts[0] else min(55, 35 + 5 * counts[1]) if counts[1]
                 else 10 if found else 0)
        goal = [score, self.cpu, psutil.virtual_memory().percent] + counts
        self.now = [v + (g - v) * 0.15 for v, g in zip(self.now, goal)]
        score, cpu, ram, *bars = self.now

        for i, (name, color) in enumerate(SEV.items()):
            x = i * W / 4
            panel(x + 4, 4, x + W / 4 - 4, 74, color)
            text(x + 20, 26, self.t(name), 10, mute, "w"); text(x + 20, 53, f"{bars[i]:.0f}", 19, color, "w")

        # speedometer and rings
        for i in range(3): panel(i * W / 3 + 4, 84, (i + 1) * W / 3 - 4, 280)
        x, y = W / 6, 205
        for start, name in ((120, "Low"), (60, "Medium"), (0, "High")):
            c.create_arc(x - 85, y - 85, x + 85, y + 85, start=start, extent=59, style="arc", outline=SEV[name], width=14)
        a = math.radians(180 - 1.8 * score)
        c.create_line(x, y, x + 68 * math.cos(a), y - 68 * math.sin(a), fill=fg, width=4, arrow="last")
        c.create_oval(x - 7, y - 7, x + 7, y + 7, fill=acc, outline="")
        text(x, 236, f"{score:.0f}" if found else "--", 18)
        text(x, 264, self.t(self.level()), 10, mute)
        for x, val, name, color in ((W / 2, cpu, "CPU", acc), (W * 5 / 6, ram, "RAM", "#c056ff")):
            box = (x - 72, 100, x + 72, 244)
            c.create_oval(*box, outline=line, width=12)
            c.create_arc(*box, start=90, extent=-3.599 * val, style="arc", outline=color, width=12)
            spin = self.frame * 4 % 360
            c.create_arc(x - 56, 116, x + 56, 228, start=-spin, extent=50, style="arc", outline=color, width=2)
            text(x, 172, f"{val:.0f}%", 20, color); text(x, 264, name, 10, mute)

        # history graph
        mid = W * 0.6
        panel(4, 290, mid - 4, H - 4, acc)
        text(18, 310, self.t("graph"), 11, fg, "w"); text(mid - 18, 310, time.strftime("%H:%M:%S"), 11, acc, "e")
        top, bottom = 330, H - 18
        for i in range(5):
            gy = top + i * (bottom - top) / 4
            c.create_line(18, gy, mid - 18, gy, fill=line, dash=(2, 4))
        for idx, color in ((0, acc), (1, "#c056ff")):
            pts = [v for i, h in enumerate(self.hist) for v in
                   (18 + i * (mid - 36) / 59, bottom - h[idx] * (bottom - top) / 100)]
            if len(pts) > 3: c.create_line(*pts, fill=color, width=3, smooth=True)

        # alerts
        panel(mid + 4, 290, W - 4, H - 4, SEV["High"])
        text(mid + 18, 310, self.t("alerts"), 11, fg, "w")
        alerts = [f for f in found if f[0] in ("High", "Medium")][:max(1, int((H - 340) / 44))]
        for i, (sev, key, info) in enumerate(alerts):
            y = 340 + i * 44
            c.create_oval(mid + 18, y - 4, mid + 26, y + 4, fill=SEV[sev], outline="")
            text(mid + 34, y, self.t(key)[:42], 10, fg, "w"); text(mid + 34, y + 18, str(info)[:48], 8, mute, "w")
        if not alerts:
            text((mid + W) / 2, (H + 290) / 2, self.t("none") if not found else "✔", 12, mute)

if __name__ == "__main__":
    Premium().mainloop()
