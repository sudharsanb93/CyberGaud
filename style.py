"""Design + animations. Keep beside premium_app.py and cyber_dashboard.py. Run: python style.py"""
import math
import tkinter as tk
import premium_app as pa

# ===== STYLE (edit like CSS) =====
# background, card, text, muted text, border, accent
pa.DARK = ("#05060f", "#0e1326", "#eef4ff", "#8b98b8", "#26305a", "#00f5d4")
pa.LIGHT = ("#f4f6fb", "#ffffff", "#111827", "#6b7280", "#dde3f0", "#6d28d9")
pa.SEV.update(High="#ff2e63", Medium="#ffb703", Low="#06d6a0", Info="#4cc9f0")
pa.FONT = "Nirmala UI"
SPEED = 15          # ms per animation frame (smaller = faster)
# =================================

def mix(a, b, t):
    return "#" + "".join(f"{round(int(a[i:i+2], 16) * (1 - t) + int(b[i:i+2], 16) * t):02x}" for i in (1, 3, 5))

class Styled(pa.Premium):
    gen = 0

    def button(self, parent, text, cmd, solid=True):
        b = super().button(parent, text, cmd, solid)
        def flash(_):
            base = b.cget("bg")
            def fade(i):
                if b.winfo_exists():
                    b.config(bg=mix("#ffffff", base, i / 8))
                    if i < 8: b.after(SPEED * 2, fade, i + 1)
            fade(0)
        b.bind("<ButtonPress-1>", flash, add="+")
        return b

    def show(self, page):
        """Page change: curtain wipe with a neon edge."""
        super().show(page)
        cover = tk.Frame(self, bg=self.c[0])
        tk.Frame(cover, bg=self.c[5], width=4).pack(side="left", fill="y")
        def wipe(i):
            if not cover.winfo_exists(): return
            if i > 14: return cover.destroy()
            full = self.winfo_width() - 220
            done = int(full * (1 - (1 - i / 15) ** 3))
            cover.place(x=220 + done, y=0, width=full - done, relheight=1)
            self.after(SPEED, wipe, i + 1)
        wipe(0)

    def render(self):
        self.gen += 1
        super().render()
        tree = self.tree
        if not tree: return
        if self.page in self.busy:
            self.radar()
        else:  # result rows appear one by one
            rows = tree.get_children()[:30]
            for r in rows: tree.detach(r)
            def add(i, gen=self.gen):
                if gen == self.gen and tree.winfo_exists() and i < len(rows):
                    tree.move(rows[i], "", i)
                    self.after(45, add, i + 1)
            add(0)

    def radar(self):
        bg, card, fg, mute, line, acc = self.c
        cv = tk.Canvas(self.tree, width=220, height=220, bg=card, highlightthickness=0)
        cv.place(relx=.5, rely=.5, anchor="center")
        def spin(a, gen=self.gen):
            if not cv.winfo_exists(): return
            if gen != self.gen: return cv.destroy()
            cv.delete("all")
            for r in (100, 68, 36): cv.create_oval(110 - r, 110 - r, 110 + r, 110 + r, outline=line, width=2)
            for k in range(18, -1, -1):
                t = math.radians(a - k * 3)
                cv.create_line(110, 110, 110 + 100 * math.cos(t), 110 + 100 * math.sin(t),
                               fill=mix(acc, card, k / 19), width=4)
            self.after(SPEED * 2, spin, a + 8)
        spin(0)

    def poll(self):
        before = set(self.busy)
        super().poll()
        for k in before - self.busy:
            self.toast(f"✔  {self.t(k)}: {self.t('done').split('.')[0]}")

    def toast(self, message):
        box = tk.Label(self, text=message, bg=self.c[5], fg=self.c[0], font=(pa.FONT, 11, "bold"), padx=18, pady=12)
        def move(i):
            if not box.winfo_exists(): return
            if i > 130: return box.destroy()
            off = max(0, 12 - i, i - 118) * 30
            box.place(relx=1, rely=1, x=-20 + off, y=-20, anchor="se")
            self.after(20, move, i + 1)
        move(0)

    def ask(self, e):
        """Chatbot reply with typing effect."""
        count = len(self.chat)
        super().ask(e)
        if len(self.chat) == count: return
        log, answer, gen = self.log, self.chat[-1].split("\n", 1)[1], self.gen
        log.config(state="normal"); log.delete(f"end-{len(answer) + 2}c", "end-1c"); log.config(state="disabled")
        def type_(i):
            if gen != self.gen or not log.winfo_exists(): return
            log.config(state="normal")
            log.insert("end-1c", answer[i:i + 3] + ("\n" if i + 3 >= len(answer) else ""), "bot")
            log.config(state="disabled"); log.see("end")
            if i + 3 < len(answer): self.after(SPEED, type_, i + 3)
        type_(0)

if __name__ == "__main__":
    Styled().mainloop()
