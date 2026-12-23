"""CyberGuard: read-only security monitor. Run: pip install psutil && python cyber_guard.py"""
import hashlib, ipaddress, math, os, platform, queue, subprocess, tempfile, threading, time
import tkinter as tk
from tkinter import ttk, filedialog
from urllib.parse import urlparse
import psutil

WIN = platform.system() == "Windows"

# key: (English, Tamil)
T = {
 "title": ("AI-Based Endpoint Security and Phishing Detection System", "AI அடிப்படையிலான கணினிப் பாதுகாப்பு மற்றும் ஃபிஷிங் கண்டறியும் அமைப்பு"),
 "dash": ("Dashboard", "முகப்புப் பலகை"), "vuln": ("Vulnerabilities", "பலவீனங்கள்"),
 "url": ("Phishing URL", "ஃபிஷிங் இணைப்பு"), "act": ("Activity", "செயல்பாடுகள்"),
 "file": ("File Scanner", "கோப்பு ஆய்வு"), "chat": ("Assistant", "உதவியாளர்"),
 "scan": ("Scan now", "ஆய்வு செய்"), "folder": ("Choose folder and scan", "கோப்புறையைத் தேர்ந்து ஆய்வு செய்"),
 "check": ("Check URL", "இணைப்பைச் சோதி"), "report": ("Save report", "அறிக்கையைச் சேமி"),
 "lang": ("தமிழ்", "English"), "theme": ("Light / Dark", "ஒளி / இருள்"), "send": ("Ask", "கேள்"),
 "level": ("Threat level", "அச்சுறுத்தல் நிலை"), "busy": ("Scanning...", "ஆய்வு நடக்கிறது..."),
 "High": ("High", "அதிகம்"), "Medium": ("Medium", "நடுத்தரம்"), "Low": ("Low", "குறைவு"),
 "Info": ("Info", "தகவல்"), "none": ("Not scanned", "ஆய்வு செய்யப்படவில்லை"),
 "os": ("Operating system", "இயங்குதளம்"), "fw": ("Firewall disabled", "ஃபயர்வால் அணைக்கப்பட்டுள்ளது"),
 "fwok": ("Firewall enabled", "ஃபயர்வால் இயங்குகிறது"),
 "av": ("Defender real-time protection is off", "Defender நேரடிப் பாதுகாப்பு அணைந்துள்ளது"),
 "avok": ("Defender real-time protection is on", "Defender நேரடிப் பாதுகாப்பு இயங்குகிறது"),
 "patch": ("Last Windows update installed", "கடைசியாக நிறுவிய Windows புதுப்பிப்பு"),
 "old": ("Software update available", "மென்பொருள் புதுப்பிப்பு உள்ளது"),
 "unknown": ("Could not check", "சோதிக்க முடியவில்லை"),
 "port": ("Risky port open to network", "ஆபத்தான போர்ட் திறந்துள்ளது"),
 "proc": ("Program running from temp folder", "தற்காலிகக் கோப்புறையிலிருந்து நிரல் இயங்குகிறது"),
 "conn": ("Connection to a suspicious port", "சந்தேகத்திற்குரிய போர்ட்டுடன் இணைப்பு"),
 "login": ("Failed logins in last 24 hours", "24 மணி நேரத்தில் தோல்வியுற்ற உள்நுழைவுகள்"),
 "bad": ("Matches known test malware", "அறியப்பட்ட சோதனை தீம்பொருளுடன் பொருந்துகிறது"),
 "double": ("Disguised double extension", "ஏமாற்றும் இரட்டை நீட்டிப்பு"),
 "script": ("Suspicious script commands", "சந்தேகத்திற்குரிய ஸ்கிரிப்ட் கட்டளைகள்"),
 "done": ("Scan finished. Items checked", "ஆய்வு முடிந்தது. சோதித்தவை"),
 "nosign": ("No warning signs found (not a guarantee)", "எச்சரிக்கை அறிகுறி இல்லை (உறுதி அல்ல)"),
 "invalid": ("Invalid URL", "தவறான இணைப்பு"),
 "http": ("No HTTPS", "HTTPS இல்லை"), "ip": ("IP address instead of a name", "பெயருக்குப் பதில் IP முகவரி"),
 "at": ("Contains @ before the real host", "உண்மையான தளத்திற்கு முன் @ உள்ளது"),
 "puny": ("Look-alike characters in domain", "டொமைனில் போலித் தோற்ற எழுத்துகள்"),
 "sub": ("Too many subdomains", "அதிகமான துணை டொமைன்கள்"), "short": ("Shortened link", "சுருக்கப்பட்ட இணைப்பு"),
 "brand": ("Brand name on an unofficial domain", "அதிகாரப்பூர்வமற்ற டொமைனில் நிறுவனப் பெயர்"),
 "word": ("Pressure or login words", "உள்நுழைவு / அவசரச் சொற்கள்"),
}

# chatbot topics: keywords, English, Tamil
KB = [
 (("phish", "link", "ஃபிஷிங்", "இணைப்பு"), "Do not open unexpected links. Type the official address yourself. If you entered a password, change it and turn on 2FA.",
  "எதிர்பாராத இணைப்புகளைத் திறக்காதீர்கள். அதிகாரப்பூர்வ முகவரியை நீங்களே தட்டச்சு செய்யுங்கள். கடவுச்சொல் கொடுத்திருந்தால் உடனே மாற்றி 2FA இயக்குங்கள்."),
 (("password", "login", "கடவுச்சொல்", "உள்நுழைவு"), "Use a long, unique password for each account, a password manager and 2FA.",
  "ஒவ்வொரு கணக்கிற்கும் நீளமான தனித்தனிக் கடவுச்சொல், password manager, 2FA பயன்படுத்துங்கள்."),
 (("virus", "malware", "file", "வைரஸ்", "கோப்பு"), "Do not open the file. Run a full antivirus scan. Disconnect from the network if you see unusual activity.",
  "அந்தக் கோப்பைத் திறக்காதீர்கள். முழு antivirus ஆய்வு செய்யுங்கள். வழக்கத்திற்கு மாறான செயல்பாடு இருந்தால் இணையத்தைத் துண்டியுங்கள்."),
 (("firewall", "port", "update", "ஃபயர்வால்", "போர்ட்", "புதுப்பி"), "Keep the firewall on, install updates, and disable services you do not use.",
  "ஃபயர்வாலை இயக்கத்தில் வையுங்கள், புதுப்பிப்புகளை நிறுவுங்கள், பயன்படுத்தாத சேவைகளை நிறுத்துங்கள்."),
]

def run(cmd):
    """Return command output, or None if it failed (never treat failure as safe)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors="ignore", timeout=90,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None

def ps(script):
    return run(["powershell", "-NoProfile", "-Command", "$ErrorActionPreference='Stop';" + script]) if WIN else None

def scan_vuln():
    out = [("Info", "os", platform.platform())]
    fw = ps("(Get-NetFirewallProfile | Where-Object {$_.Enabled -ne 'True'}).Name")
    out.append(("Info", "unknown", "Firewall") if fw is None else
               ("High", "fw", fw.replace("\n", ", ")) if fw else ("Low", "fwok", ""))
    av = ps("(Get-MpComputerStatus).RealTimeProtectionEnabled")
    out.append(("Low", "avok", "") if av == "True" else ("High", "av", "") if av == "False"
               else ("Info", "unknown", "Defender"))
    date = ps("(Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 1).InstalledOn.ToString('yyyy-MM-dd')")
    out.append(("Info", "patch", date) if date else ("Info", "unknown", "Windows Update"))
    up = run(["winget", "upgrade", "--accept-source-agreements"]) if WIN else None
    if up is None:
        out.append(("Info", "unknown", "winget"))
    else:
        lines = up.splitlines()
        start = next((i for i, l in enumerate(lines) if l.startswith("---")), len(lines))
        out += [("Medium", "old", l[:80]) for l in lines[start + 1:] if len(l.split()) >= 4]
    try:
        for c in psutil.net_connections("inet"):
            if c.status == "LISTEN" and c.laddr.port in (21, 23, 445, 3389) and not c.laddr.ip.startswith(("127.", "::1")):
                out.append(("Medium", "port", f"{c.laddr.ip}:{c.laddr.port}"))
    except psutil.Error:
        out.append(("Info", "unknown", "ports"))
    return out

def scan_activity():
    out, count = [], 0
    temp = os.path.normcase(tempfile.gettempdir()) + os.sep
    for p in psutil.process_iter(["pid", "name", "exe"]):
        count += 1
        exe = p.info["exe"]
        if exe and os.path.normcase(exe).startswith(temp):
            out.append(("Medium", "proc", f"{p.info['name']} (PID {p.info['pid']}) {exe}"))
    try:
        for c in psutil.net_connections("inet"):
            if c.status == "ESTABLISHED" and c.raddr and c.raddr.port in (1337, 4444, 5555, 6667, 31337):
                out.append(("High", "conn", f"{c.raddr.ip}:{c.raddr.port} PID {c.pid}"))
    except psutil.Error:
        out.append(("Info", "unknown", "network"))
    n = ps("$e=Get-WinEvent -FilterHashtable @{LogName='Security';StartTime=(Get-Date).AddDays(-1)};"
           "@($e | Where-Object Id -eq 4625).Count")
    if n and n.isdigit():
        out.append(("Medium" if int(n) >= 5 else "Low", "login", n))
    else:
        out.append(("Info", "unknown", "login log (run as administrator)"))
    return out + [("Info", "done", str(count))]

def scan_files(folder):
    eicar = "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f"
    out, count, skipped = [], 0, 0
    for root, _, files in os.walk(folder):
        for name in files:
            if count >= 20000:
                break
            path = os.path.join(root, name)
            try:
                if os.path.getsize(path) > 20_000_000:
                    skipped += 1
                    continue
                with open(path, "rb") as f:
                    data = f.read()
            except OSError:
                skipped += 1
                continue
            count += 1
            parts = name.lower().split(".")
            if hashlib.sha256(data).hexdigest() == eicar:
                out.append(("High", "bad", path))
            if len(parts) > 2 and parts[-1] in ("exe", "scr", "bat", "cmd", "vbs", "js") and parts[-2] in ("pdf", "doc", "docx", "jpg", "png", "txt"):
                out.append(("High", "double", path))
            low = data.lower()
            if parts[-1] in ("ps1", "bat", "cmd", "vbs", "js") and any(
                    s in low for s in (b"-encodedcommand", b"downloadstring", b"invoke-expression", b"vssadmin delete")):
                out.append(("Medium", "script", path))
    return out + [("Info", "done", f"{count} (skipped: {skipped}, limit: 20000)")]

def check_url(text):
    text = text.strip()
    try:
        u = urlparse(text if "://" in text else "https://" + text)
        host = (u.hostname or "").lower().rstrip(".")
    except ValueError:
        host = ""
    if "." not in host and ":" not in host:
        return [("Info", "invalid", text)]
    hits = []
    try:
        ipaddress.ip_address(host); hits.append((3, "ip"))
    except ValueError:
        if host.count(".") > 3: hits.append((1, "sub"))
    if u.scheme == "http": hits.append((1, "http"))
    if "@" in u.netloc: hits.append((3, "at"))
    if "xn--" in host or not host.isascii(): hits.append((3, "puny"))
    if host in ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly"): hits.append((2, "short"))
    brands = {"google": ("google.com", "google.co.in"), "paypal": ("paypal.com",), "amazon": ("amazon.com", "amazon.in"),
              "microsoft": ("microsoft.com",), "sbi": ("onlinesbi.sbi", "sbi.co.in", "sbi.bank.in")}
    labels = host.replace("-", ".").split(".")
    for b, good in brands.items():
        if b in labels and not any(host == g or host.endswith("." + g) for g in good):
            hits.append((3, "brand"))
    if any(w in text.lower() for w in ("login", "verify", "secure", "update", "kyc", "reward", "otp")):
        hits.append((1, "word"))
    score = sum(s for s, _ in hits)
    level = "High" if score >= 4 else "Medium" if score >= 2 else "Low"
    return [(level, k, host) for _, k in hits] or [("Low", "nosign", host)]

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang, self.dark, self.results, self.chat = 0, True, {}, []
        self.busy, self.q = set(), queue.Queue()
        self.geometry("950x650")
        self.now, self.cpu, self.frame = [0.0]*7, 0, 0
        self.build(); self.poll(); self.animate()

    def t(self, k): return T[k][self.lang] if k in T else k

    def line(self, f): return f"[{self.t(f[0])}] {self.t(f[1])}: {f[2]}"

    def level(self):
        found = [f[0] for r in self.results.values() for f in r]
        if not found: return "none"
        return "High" if "High" in found else "Medium" if "Medium" in found else "Low"

    def build(self, tab=0):
        for w in self.winfo_children(): w.destroy()
        bg, fg, box = ("#111827", "#e5e7eb", "#1f2937") if self.dark else ("#f3f4f6", "#111827", "#ffffff")
        self.colors = dict(bg=box, fg=fg, insertbackground=fg, relief="flat", wrap="word")
        s = ttk.Style(self); s.theme_use("clam")
        s.configure(".", background=bg, foreground=fg, fieldbackground=box, font=("Nirmala UI", 10))
        s.configure("TButton", background=box)
        s.map("TButton", background=[("active", bg)])
        s.configure("TNotebook.Tab", background=box, padding=8)
        s.map("TNotebook.Tab", background=[("selected", "#2563eb")], foreground=[("selected", "white")])
        self.configure(bg=bg); self.title(self.t("title"))
        top = ttk.Frame(self, padding=8); top.pack(fill="x")
        for k, cmd in (("theme", self.toggle_theme), ("lang", self.toggle_lang), ("report", self.save)):
            ttk.Button(top, text=self.t(k), command=cmd).pack(side="right", padx=3)
        self.status = ttk.Label(top, font=("Nirmala UI", 14, "bold")); self.status.pack(side="left")
        self.nb = ttk.Notebook(self); self.nb.pack(fill="both", expand=True, padx=8, pady=8)
        self.boxes = {}
        for k in ("dash", "vuln", "url", "act", "file", "chat"):
            page = ttk.Frame(self.nb, padding=8); self.nb.add(page, text=self.t(k))
            bar = ttk.Frame(page); bar.pack(fill="x", pady=(0, 6))
            if k in ("vuln", "act"):
                ttk.Button(bar, text=self.t("scan"), command=lambda k=k: self.start(k, scan_vuln if k == "vuln" else scan_activity)).pack(side="left")
            elif k == "file":
                ttk.Button(bar, text=self.t("folder"), command=self.pick).pack(side="left")
            elif k in ("url", "chat"):
                e = ttk.Entry(bar); e.pack(side="left", fill="x", expand=True)
                go = (lambda _=None, e=e: self.url(e)) if k == "url" else (lambda _=None, e=e: self.ask(e))
                e.bind("<Return>", go)
                ttk.Button(bar, text=self.t("check" if k == "url" else "send"), command=go).pack(side="left", padx=4)
            if k == "dash":
                self.cv = tk.Canvas(page, height=340, bg="#050810", highlightthickness=0)
                self.cv.pack(fill="x")
            self.boxes[k] = tk.Text(page, font=("Nirmala UI", 10), **self.colors)
            self.boxes[k].pack(fill="both", expand=True)
        self.nb.select(tab); self.render()

    def write(self, k, text):
        b = self.boxes[k]; b.config(state="normal"); b.delete("1.0", "end")
        b.insert("end", text); b.config(state="disabled")

    def render(self):
        self.status.config(text=f"{self.t('level')}: {self.t(self.level())}")
        for k in ("vuln", "url", "act", "file"):
            self.write(k, self.t("busy") if k in self.busy else "\n".join(map(self.line, self.results.get(k, []))))
        self.write("chat", "\n\n".join(self.chat))

    def dashboard(self):
        alerts = [self.line(f) for r in self.results.values() for f in r if f[0] in ("High", "Medium")]
        return "\n".join(alerts)

    def animate(self):
        if self.frame % 20 == 0: self.cpu = psutil.cpu_percent()
        self.frame += 1
        found = [f[0] for r in self.results.values() for f in r]
        n = [found.count(x) for x in ("High", "Medium", "Low", "Info")]
        score = (min(100, 70 + 10 * (n[0] - 1)) if n[0] else min(65, 40 + 5 * (n[1] - 1)) if n[1]
                 else 10 if found else 0)
        goal = [score, self.cpu, psutil.virtual_memory().percent] + n
        self.now = [v + (g - v) * 0.15 for v, g in zip(self.now, goal)]
        score, cpu, ram, *bars = self.now
        c = self.cv; c.delete("all")
        w = max(c.winfo_width(), 800)
        led = lambda x, y, text, size=12, color="#39ff14": c.create_text(x, y, text=text, fill=color, font=("Consolas", size, "bold"))
        led(w / 2, 20, time.strftime("%H:%M:%S"), 22)

        # speedometer: threat score
        x, y, r = w * 0.2, 165, 100
        for start, color in ((120, "#22c55e"), (60, "#facc15"), (0, "#ef4444")):
            c.create_arc(x - r, y - r, x + r, y + r, start=start, extent=60, style="arc", outline=color, width=16)
        ang = math.radians(180 - 1.8 * score)
        c.create_line(x, y, x + 80 * math.cos(ang), y - 80 * math.sin(ang), fill="white", width=4, arrow="last")
        c.create_oval(x - 7, y - 7, x + 7, y + 7, fill="white")
        led(x, y + 30, f"{score:.0f}" if found else "--", 20)
        led(x, y + 58, f"{self.t('level')}: {self.t(self.level())}", 10)

        # neon circular gauges: CPU and RAM
        for x, val, name, color in ((w * 0.52, cpu, "CPU", "#00e5ff"), (w * 0.79, ram, "RAM", "#ff2bd6")):
            box = (x - 70, 60, x + 70, 200)
            c.create_oval(*box, outline="#1f2937", width=12)
            for width, stipple in ((22, "gray25"), (10, "")):
                c.create_arc(*box, start=90, extent=-3.599 * val, style="arc", outline=color, width=width, outlinestipple=stipple)
            led(x, 130, f"{val:.0f}%", 20, color)
            led(x, 220, name, 11, color)

        # animated bar analytics: findings by severity
        top = max(1, max(bars))
        for i, (name, val, color) in enumerate(zip(("High", "Medium", "Low", "Info"), bars, ("#ef4444", "#facc15", "#22c55e", "#38bdf8"))):
            x = w * (0.32 + 0.14 * i)
            h = 70 * val / top
            c.create_rectangle(x - 22, 318 - h, x + 22, 318, fill=color, outline="")
            led(x, 308 - h, f"{val:.0f}", 10, color)
            led(x, 330, self.t(name), 9, color)
        self.after(50, self.animate)

    def poll(self):
        while not self.q.empty():
            k, res = self.q.get(); self.results[k] = res; self.busy.discard(k); self.render()
        if int(time.time() * 2) % 4 == 0: self.write("dash", self.dashboard())
        self.after(500, self.poll)

    def start(self, k, fn, *args):
        if k in self.busy: return
        self.busy.add(k); self.render()
        def work():
            try: res = fn(*args)
            except Exception as e: res = [("Info", "unknown", str(e))]
            self.q.put((k, res))
        threading.Thread(target=work, daemon=True).start()

    def pick(self):
        d = filedialog.askdirectory()
        if d: self.start("file", scan_files, d)

    def url(self, e):
        self.results["url"] = check_url(e.get()); self.render()

    def ask(self, e):
        q = e.get().strip()
        if not q: return
        low = q.lower()
        ans = next((entry[1 + self.lang] for entry in KB if any(w in low for w in entry[0])), None)
        if any(w in low for w in ("result", "alert", "threat", "explain", "அச்சுறுத்தல்", "விளக்க", "முடிவு")):
            found = [self.line(f) for r in self.results.values() for f in r if f[0] in ("High", "Medium")]
            ans = "\n".join(found) or self.t("none" if not self.results else "nosign")
        ans = ans or ("Ask about phishing, passwords, malware, firewall or 'explain alerts'.",
                      "ஃபிஷிங், கடவுச்சொல், வைரஸ், ஃபயர்வால் அல்லது 'அச்சுறுத்தல் விளக்கு' என்று கேளுங்கள்.")[self.lang]
        self.chat.append(f"> {q}\n{ans}"); e.delete(0, "end"); self.render()

    def toggle_lang(self):
        self.lang = 1 - self.lang; self.build(self.nb.index("current"))

    def toggle_theme(self):
        self.dark = not self.dark; self.build(self.nb.index("current"))

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="security_report.txt")
        if not path: return
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{self.t('title')} - {time.ctime()}\n{self.t('level')}: {self.t(self.level())}\n")
            for k, r in self.results.items():
                f.write(f"\n== {self.t(k)} ==\n" + "\n".join(map(self.line, r)) + "\n")

if __name__ == "__main__":
    App().mainloop()