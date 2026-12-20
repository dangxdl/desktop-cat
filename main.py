import json
import math
import os
import random
import sys
import tkinter as tk
from random import randint
from tkinter import Menu, messagebox, simpledialog

# desktop cat, kucing pixel kecil yang jalan-jalan di desktop
# aslinya project Desktop-Cat punya day (MIT), ini gue recode + tambahin fitur
# skin-nya folder PNG di assets/, satu folder = satu kucing,
# jadi orang bisa ganti-ganti atau bikin skin sendiri

FOLDER = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(FOLDER, "assets")
SAVE = os.path.join(FOLDER, "data_pet.json")

# transparannya jangan hitam, nanti kucing yang hitam ikut ilang
TRANSPARAN = "#ff00ff"

# nomor event buat animasi tidur/bangun, warisan dari kode aslinya
sleep_num = [19, 20, 21, 22, 23, 24, 25]  # 12 = mau tidur, 26 = bangun


def cari_skin():
    # skin = folder di assets yang punya idle1.png,
    # jadi folder baru otomatis muncul di menu tanpa restart
    skin = []
    try:
        for nama in os.listdir(ASSETS):
            if os.path.isfile(os.path.join(ASSETS, nama, "idle1.png")):
                skin.append(nama)
    except:
        pass
    skin.sort()
    if "cream" in skin:  # cream taruh paling depan, itu default-nya
        skin.remove("cream")
        skin.insert(0, "cream")
    return skin


def load_data():
    data = {"nama": "Mochi", "skin": "cream"}
    try:
        lama = json.load(open(SAVE, encoding="utf-8"))
        data["nama"] = lama.get("nama", data["nama"])
        data["skin"] = lama.get("skin", data["skin"])
    except:
        pass
    return data


def save_data(data):
    try:
        json.dump(data, open(SAVE, "w", encoding="utf-8"), indent=2)
    except:
        pass


class Ket:
    def __init__(self):
        self.window = tk.Tk()
        self.data = load_data()
        self.skin_list = cari_skin()
        if self.data["skin"] not in self.skin_list:
            self.data["skin"] = self.skin_list[0] if self.skin_list else "cream"

        self.lebar, self.tinggi = 66, 58  # kucingnya sendiri tampil 40x36
        self.load_frames()

        # area layar tanpa taskbar, kalau pywin32 ga ada ya layar penuh aja
        self.screen_width = self.window.winfo_screenwidth()
        self.work_height = self.window.winfo_screenheight() - 48
        try:
            from win32api import GetMonitorInfo, MonitorFromPoint
            area = GetMonitorInfo(MonitorFromPoint((0, 0))).get("Work")
            self.screen_width, self.work_height = area[2], area[3]
        except:
            pass

        self.x = int(self.screen_width * 0.8)
        self.y = self.work_height - self.tinggi

        self.i_frame = 0
        self.state = 0
        self.event_number = 1
        self.frame = self.idle[0]
        self.frame_timer = 0
        self.tick = 0
        self.arah_jalan = 1  # 1 ke kanan, -1 ke kiri
        self.geser_y = 0

        self.main_cursor = False
        self.diam_timer = 0
        self.timer_bangun = 0
        self.timer_tidur = 0
        self.ngulet_timer = 0
        self.timer_istirahat = 0
        self.bosan_timer = 0

        self.manjat = False
        self.fase_manjat = ""
        self.target_pinggir = 0
        self.timer_manjat = 0
        self.loncat_vx = self.loncat_vy = 0

        self.jatuh = False
        self.jatuh_vy = 0
        self.lompat = False
        self.lompat_vy = 0
        self.lompat_sisa = 0

        self.boker = False
        self.fase_boker = ""
        self.timer_boker = 0
        self.tanah = []

        self.kardus = False
        self.fase_kardus = ""
        self.timer_kardus = 0
        self.kardus_x = 0
        self.kardus_window = None

        self.bola_aktif = False
        self.bola_window = None
        self.bola_canvas = None
        self.bola_x = self.bola_y = 0
        self.bola_vx = self.bola_vy = 0
        self.bola_timer = 0
        self.bola_cooldown = 0

        self.partikel = []
        self.klik_terakhir = []
        self.marah_sampai = 0
        self.drag_x = self.drag_y = 0
        self.sedang_drag = False

        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.configure(bg=TRANSPARAN)
        try:
            self.window.wm_attributes("-transparentcolor", TRANSPARAN)
        except:
            pass
        self.canvas = tk.Canvas(self.window, width=self.lebar, height=self.tinggi,
                                bg=TRANSPARAN, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.window.geometry(f"{self.lebar}x{self.tinggi}+{self.x}+{self.y}")

        self.canvas.bind("<ButtonPress-1>", self.mulai_klik)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", self.lepas_klik)
        self.canvas.bind("<Button-3>", self.tampil_menu)
        self.canvas.bind("<Button-2>", self.keluar)  # klik tengah buat nutup
        self.window.bind("<Escape>", self.keluar)

        self.pasang_autostart()
        self.window.after(50, self.update)
        self.window.mainloop()

    def load_frames(self):
        folder = os.path.join(ASSETS, self.data["skin"])

        def ambil(nama):
            # zoom 5x terus subsample 9x, 72x64 jadi 40x36 pixelnya tetap kotak
            return tk.PhotoImage(file=os.path.join(folder, nama)).zoom(5, 5).subsample(9, 9)

        self.idle = [ambil(f"idle{i}.png") for i in range(1, 5)]
        self.idle_to_sleeping = [ambil(f"sleeping{i}.png") for i in range(1, 7)]
        self.sleeping = [ambil(f"zzz{i}.png") for i in range(1, 5)]
        self.sleeping_to_idle = list(reversed(self.idle_to_sleeping))
        self.walking_left = [ambil(f"walkingleft{i}.png") for i in range(1, 5)]
        self.walking_right = [ambil(f"walkingright{i}.png") for i in range(1, 5)]
        self.angry = ambil("angry.png")
        try:
            self.climbing_left = [ambil(f"climbingleft{i}.png") for i in range(1, 5)]
            self.climbing_right = [ambil(f"climbingright{i}.png") for i in range(1, 5)]
        except:  # skin bikinan orang belum tentu punya frame manjat
            self.climbing_left = self.walking_left
            self.climbing_right = self.walking_right

    def frame_jalan(self, ke_kanan):
        jalan = self.walking_right if ke_kanan else self.walking_left
        self.state = 5 if ke_kanan else 4
        self.frame = jalan[(self.tick // 3) % len(jalan)]

    def animate(self, array, a, b):
        if self.i_frame < len(array) - 1:
            self.i_frame += 1
        else:
            self.i_frame = 0
            self.event_number = randint(a, b)

    def update(self):
        self.tick += 1
        if self.event_number not in [12, 26] and self.event_number not in sleep_num:
            self.timer_bangun += 1
            self.timer_istirahat += 1
        self.update_bola()
        mouse_x = self.window.winfo_pointerx()
        mouse_y = self.window.winfo_pointery()
        jarak_mouse = math.hypot(mouse_x - (self.x + self.lebar / 2),
                                 mouse_y - (self.y + self.tinggi / 2))

        if self.sedang_drag:
            # diangkat, kakinya goyang-goyang
            self.state = 8
            jalan = self.walking_left if (self.tick // 2) % 2 == 0 else self.walking_right
            self.frame = jalan[self.tick % len(jalan)]

        elif self.tick < self.marah_sampai:
            self.state = 0  # lagi marah berhenti dulu, jangan tetap jalan
            self.frame = self.angry

        elif self.event_number == 12:  # proses mau tidur
            self.state = 1
            self.frame = self.idle_to_sleeping[self.i_frame % len(self.idle_to_sleeping)]
            if self.frame_timer >= 3:
                self.frame_timer = 0
                self.animate(self.idle_to_sleeping, 19, 19)

        elif self.event_number in sleep_num:  # lagi tidur
            self.state = 2
            self.frame = self.sleeping[self.i_frame % len(self.sleeping)]
            self.timer_tidur -= 1
            if self.timer_tidur <= 0:
                self.bangun()
            elif self.main_cursor and jarak_mouse > 220:
                self.bangun()  # mouse-nya pergi jauh, bangun ngejar lagi
            elif self.frame_timer >= 8:
                self.frame_timer = 0
                self.i_frame = (self.i_frame + 1) % len(self.sleeping)

        elif self.event_number == 26:  # proses bangun
            self.state = 3
            self.frame = self.sleeping_to_idle[self.i_frame % len(self.sleeping_to_idle)]
            if self.frame_timer >= 3:
                self.frame_timer = 0
                self.animate(self.sleeping_to_idle, 1, 1)
                if self.event_number == 1:
                    self.ngulet_timer = 40  # ngulet dulu sekitar 2 detik

        elif self.ngulet_timer > 0:
            self.state = 9
            self.ngulet_timer -= 1
            self.frame = self.sleeping_to_idle[(self.tick // 5) % len(self.sleeping_to_idle)]

        elif self.jatuh:
            self.update_jatuh()
        elif self.lompat:
            self.update_lompat()
        elif self.bola_aktif:
            self.kejar_bola()

        elif self.main_cursor:
            if not self.kejar_mouse(mouse_x, mouse_y):
                # udah deket mouse, diam aja. kelamaan diam dia tidur
                self.state = 0
                self.frame = self.idle[(self.tick // 8) % len(self.idle)]
                self.diam_timer += 1
                if self.diam_timer > 600:  # sekitar 30 detik
                    self.diam_timer = 0
                    self.mulai_tidur()

        elif self.kardus:
            self.update_kardus()
        elif self.boker:
            self.update_boker()
        elif self.manjat:
            self.update_manjat()

        else:
            # ga diajak main, jalan-jalan sendiri. lama-lama bosan
            self.jalan_sendiri()
            self.bosan_timer += 1
            if self.timer_bangun >= 6000:  # udah bangun 5 menit, tidur dulu
                self.mulai_tidur()
            elif self.timer_istirahat >= 72000:  # 1 jam, pengingat istirahat
                self.timer_istirahat = 0
                self.lompat = True
                self.lompat_sisa = 3
                self.lompat_vy = -11
            elif self.bosan_timer > 500:  # sekitar 25 detik ga diajak main
                pilihan = random.random()
                if pilihan < 0.3:
                    self.mulai_manjat()
                elif pilihan < 0.55:
                    self.mulai_ngintip()
                elif pilihan < 0.75:
                    self.mulai_boker()
                else:
                    self.mulai_kardus()

        self.frame_timer += 1
        if not self.sedang_drag:
            self.window.geometry(f"+{self.x}+{self.y}")
        self.gambar()
        self.window.after(50, self.update)

    def kejar_mouse(self, mouse_x, mouse_y):
        # targetnya di bawah cursor dikit biar ga nutupin mouse-nya
        target_x = max(0, min(mouse_x - self.lebar // 2, self.screen_width - self.lebar))
        target_y = max(0, min(mouse_y + 8, self.work_height - self.tinggi))
        dx, dy = target_x - self.x, target_y - self.y
        jarak = math.hypot(dx, dy)
        if jarak < 35:
            return False
        self.diam_timer = 0
        kecepatan = min(14, max(3, jarak / 12))
        self.x += round(dx / jarak * kecepatan)
        self.y += round(dy / jarak * kecepatan)
        self.frame_jalan(dx >= 0)
        return True

    def update_jatuh(self):
        bawah = self.work_height - self.tinggi
        self.state = 7
        self.frame = self.walking_right[(self.tick // 3) % len(self.walking_right)]
        self.y += round(self.jatuh_vy)
        self.jatuh_vy = min(22, self.jatuh_vy + 2.2)
        if self.y >= bawah:
            self.y = bawah
            self.jatuh = False
            self.state = 0
            self.frame = self.idle[0]

    def update_lompat(self):
        # lompat-lompat kecil buat pengingat istirahat
        bawah = self.work_height - self.tinggi
        self.state = 7
        self.frame = self.idle[0]
        self.y += round(self.lompat_vy)
        self.lompat_vy = min(22, self.lompat_vy + 2.2)
        if self.y >= bawah:
            self.y = bawah
            self.lompat_sisa -= 1
            if self.lompat_sisa > 0:
                self.lompat_vy = -11
            else:
                self.lompat = False
                self.state = 0

    def window_kecil(self, lebar, tinggi):
        # window transparan buat bola sama kardus
        win = tk.Toplevel(self.window)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg=TRANSPARAN)
        try:
            win.wm_attributes("-transparentcolor", TRANSPARAN)
        except:
            pass
        canvas = tk.Canvas(win, width=lebar, height=tinggi, bg=TRANSPARAN,
                           highlightthickness=0, bd=0)
        canvas.pack()
        return win, canvas

    def lempar_bola(self):
        if self.lagi_tidur():
            self.bangun()
        self.manjat = False
        self.bosan_timer = 0
        self.bola_aktif = True
        self.bola_timer = 600  # main sekitar 30 detik
        self.bola_cooldown = 0
        self.bola_x = self.x + self.lebar // 2
        self.bola_y = self.y
        self.bola_vx = random.choice([-10, 10])
        self.bola_vy = -12
        if self.bola_window is None:
            self.bola_window, c = self.window_kecil(22, 22)
            self.bola_canvas = c
            c.create_oval(2, 2, 20, 20, fill="#f472b6", outline="#be185d", width=2)
            c.create_arc(2, 5, 20, 17, start=0, extent=180, outline="#be185d", width=1)
            c.create_arc(5, 2, 17, 20, start=90, extent=180, outline="#be185d", width=1)
            c.create_line(4, 16, 18, 6, fill="#be185d", width=1)
        self.bola_window.deiconify()
        self.bola_window.geometry(f"22x22+{int(self.bola_x)}+{int(self.bola_y)}")

    def update_bola(self):
        if not self.bola_aktif:
            return
        self.bola_timer -= 1
        if self.bola_cooldown > 0:
            self.bola_cooldown -= 1
        self.bola_x += self.bola_vx
        self.bola_y += self.bola_vy
        self.bola_vy = min(18, self.bola_vy + 1.4)
        lantai = self.work_height - 22
        if self.bola_y >= lantai:
            self.bola_y = lantai
            self.bola_vy = -abs(self.bola_vy) * 0.65
            self.bola_vx *= 0.92
            if abs(self.bola_vy) < 2:
                self.bola_vy = 0
        if self.bola_x <= 0:
            self.bola_x = 0
            self.bola_vx = abs(self.bola_vx)
        elif self.bola_x >= self.screen_width - 22:
            self.bola_x = self.screen_width - 22
            self.bola_vx = -abs(self.bola_vx)
        if self.bola_window is not None:
            self.bola_window.geometry(f"+{int(self.bola_x)}+{int(self.bola_y)}")
        if self.bola_timer <= 0:
            self.bola_aktif = False
            if self.bola_window is not None:
                self.bola_window.withdraw()

    def kejar_bola(self):
        target_x = max(0, min(self.bola_x + 11 - self.lebar // 2,
                              self.screen_width - self.lebar))
        target_y = max(0, min(self.bola_y + 11 - self.tinggi // 2,
                              self.work_height - self.tinggi))
        dx, dy = target_x - self.x, target_y - self.y
        jarak = math.hypot(dx, dy)
        if jarak < 35:
            self.state = 0
            self.frame = self.idle[(self.tick // 8) % len(self.idle)]
            if self.bola_cooldown == 0:  # pukul bolanya biar mantul lagi
                self.bola_vx = random.choice([-10, -8, 8, 10])
                self.bola_vy = -11
                self.bola_cooldown = 25
            return
        kecepatan = min(12, max(3, jarak / 12))
        self.x += round(dx / jarak * kecepatan)
        self.y += round(dy / jarak * kecepatan)
        self.frame_jalan(dx >= 0)

    def jalan_sendiri(self):
        bawah = self.work_height - self.tinggi
        if self.y < bawah:  # turun dulu kalau habis main cursor di atas
            self.y = min(bawah, self.y + 4)
            self.frame = self.idle[(self.tick // 8) % len(self.idle)]
            return
        self.y = bawah
        # jalan terus dari ujung desktop ke ujung desktop
        self.x += 3 * self.arah_jalan
        if self.x <= 0:
            self.x = 0
            self.arah_jalan = 1
        elif self.x >= self.screen_width - self.lebar:
            self.x = self.screen_width - self.lebar
            self.arah_jalan = -1
        self.frame_jalan(self.arah_jalan > 0)

    def gambar_kardus(self, c, x, y, lebar=52, tinggi=30):
        c.create_polygon(x, y + 8, x + 10, y, x + lebar - 10, y, x + lebar, y + 8,
                         fill="#b45309", outline="#78350f")
        c.create_rectangle(x, y + 8, x + lebar, y + tinggi,
                           fill="#d97706", outline="#78350f")
        c.create_line(x + lebar / 2, y + 8, x + lebar / 2, y + tinggi, fill="#92400e")

    def mulai_kardus(self):
        # ada kardus muncul di tempat random, dia nyamperin terus masuk
        self.kardus = True
        self.fase_kardus = "ke kardus"
        self.kardus_x = random.randint(60, max(61, self.screen_width - 120))
        if self.kardus_window is None:
            self.kardus_window, canvas = self.window_kecil(54, 34)
            self.gambar_kardus(canvas, 1, 2)
        self.kardus_window.deiconify()
        self.kardus_window.geometry(f"54x34+{self.kardus_x}+{self.work_height - 34}")

    def jalan_ke(self, tujuan, kecepatan=5):
        # jalan horizontal ke tujuan, balikin True kalau udah sampai
        if self.x < tujuan:
            self.frame_jalan(True)
            self.x = min(tujuan, self.x + kecepatan)
        elif self.x > tujuan:
            self.frame_jalan(False)
            self.x = max(tujuan, self.x - kecepatan)
        return self.x == tujuan

    def update_kardus(self):
        bawah = self.work_height - self.tinggi
        tujuan = self.kardus_x + 27 - self.lebar // 2

        if self.fase_kardus == "ke kardus":
            self.y = bawah
            samping = tujuan - 46 if self.x < tujuan else tujuan + 46
            if self.jalan_ke(samping):  # berhenti di samping kardus dulu
                self.fase_kardus = "loncat masuk"
                self.timer_kardus = 16
                self.kardus_dari = self.x

        elif self.fase_kardus == "loncat masuk":
            self.timer_kardus -= 1
            maju = 1 - self.timer_kardus / 16
            self.x = int(self.kardus_dari + (tujuan - self.kardus_dari) * maju)
            self.y = bawah - int(34 * 4 * maju * (1 - maju))  # melengkung
            jalan = self.walking_right if tujuan > self.kardus_dari else self.walking_left
            self.frame = jalan[self.tick % len(jalan)]
            if self.timer_kardus <= 0:
                self.x, self.y = tujuan, bawah
                self.fase_kardus = "nongol"
                self.timer_kardus = 110  # betah di kardus sekitar 5,5 detik
                if self.kardus_window is not None:
                    self.kardus_window.withdraw()

        elif self.fase_kardus == "nongol":
            # badannya tenggelam di kardus, cuma kepala yang nongol
            self.state = 0
            self.frame = self.idle[(self.tick // 10) % len(self.idle)]
            self.geser_y = 5 if (self.tick // 14) % 2 == 0 else 2
            self.timer_kardus -= 1
            if self.timer_kardus <= 0:
                self.fase_kardus = "loncat keluar"
                self.timer_kardus = 16
                self.geser_y = 0
                arah = 1 if self.kardus_x < self.screen_width / 2 else -1
                self.kardus_dari = self.x
                self.kardus_tujuan = self.x + arah * 56
                if self.kardus_window is not None:
                    self.kardus_window.deiconify()

        elif self.fase_kardus == "loncat keluar":
            self.timer_kardus -= 1
            maju = 1 - self.timer_kardus / 16
            self.x = int(self.kardus_dari + (self.kardus_tujuan - self.kardus_dari) * maju)
            self.y = bawah - int(34 * 4 * maju * (1 - maju))
            jalan = self.walking_right if self.kardus_tujuan > self.kardus_dari else self.walking_left
            self.frame = jalan[self.tick % len(jalan)]
            if self.timer_kardus <= 0:
                self.y = bawah
                self.fase_kardus = "keluar"

        elif self.fase_kardus == "keluar":
            arah = 1 if self.kardus_x < self.screen_width / 2 else -1
            self.frame_jalan(arah > 0)
            self.x += arah * 5
            if abs(self.x - tujuan) > 130:
                self.kardus = False
                self.fase_kardus = ""
                self.bosan_timer = 0
                if self.kardus_window is not None:
                    self.kardus_window.withdraw()

    def mulai_boker(self):
        # kebelet, garuk-garuk tanah dulu baru jongkok
        self.boker = True
        self.fase_boker = "garuk"
        self.timer_boker = 60  # garuk sekitar 3 detik
        self.y = self.work_height - self.tinggi

    def update_boker(self):
        self.state = 10
        self.timer_boker -= 1
        jalan = self.walking_right if self.arah_jalan > 0 else self.walking_left

        if self.fase_boker in ("garuk", "nutup"):
            self.frame = jalan[(self.tick // 2) % len(jalan)]
            self.geser_y = 1 if (self.tick // 2) % 2 == 0 else 0
            if self.tick % 2 == 0:  # tanahnya beterbangan
                self.tanah.append({
                    "x": self.lebar / 2 + self.arah_jalan * 16,
                    "y": self.tinggi - 12,
                    "vx": -self.arah_jalan * random.uniform(1, 3),
                    "vy": random.uniform(-3, -1),
                    "umur": 14,
                })
            if self.timer_boker <= 0:
                if self.fase_boker == "garuk":
                    self.fase_boker = "jongkok"
                    self.timer_boker = 50  # jongkok sekitar 2,5 detik
                else:
                    self.boker = False
                    self.fase_boker = ""
                    self.geser_y = 0
                    self.bosan_timer = 0

        elif self.fase_boker == "jongkok":
            self.frame = self.idle[0]  # diam jongkok, badan naik turun ngeden
            self.geser_y = 3 if (self.tick // 6) % 2 == 0 else 1
            if self.timer_boker <= 0:
                self.fase_boker = "nutup"
                self.timer_boker = 40  # garuk lagi buat nutup, sekitar 2 detik

    def mulai_manjat(self):
        self.manjat = True
        self.fase_manjat = "ke pinggir"
        self.target_pinggir = 0 if self.x < self.screen_width / 2 else self.screen_width - self.lebar

    def mulai_ngintip(self):
        # sembunyi di pinggir layar, cuma sebagian badannya yang nongol
        self.manjat = True
        self.fase_manjat = "ngintip jalan"
        self.target_pinggir = -self.lebar + 30 if self.x < self.screen_width / 2 else self.screen_width - 30

    def update_manjat(self):
        bawah = self.work_height - self.tinggi

        if self.fase_manjat == "ngintip jalan":
            self.y = bawah
            if self.jalan_ke(self.target_pinggir):
                self.fase_manjat = "ngintip"
                self.timer_manjat = 70

        elif self.fase_manjat == "ngintip":
            self.state = 0
            self.frame = self.idle[(self.tick // 8) % len(self.idle)]
            arah_masuk = 1 if self.target_pinggir < 0 else -1
            nongol = 7 if (self.tick // 12) % 2 == 0 else 0
            self.x = self.target_pinggir + arah_masuk * nongol
            self.timer_manjat -= 1
            if self.timer_manjat <= 0:
                self.fase_manjat = "ngintip balik"

        elif self.fase_manjat == "ngintip balik":
            tujuan = 0 if self.target_pinggir < 0 else self.screen_width - self.lebar
            if self.jalan_ke(tujuan):
                self.manjat = False
                self.bosan_timer = 0

        elif self.fase_manjat == "ke pinggir":
            if self.y < bawah:
                self.y = min(bawah, self.y + 4)
            sampai = self.jalan_ke(self.target_pinggir)
            if sampai and self.y == bawah:
                self.fase_manjat = "naik"
                self.state = 6
                self.frame = self.climbing_left[0] if self.target_pinggir == 0 else self.climbing_right[0]

        elif self.fase_manjat == "naik":
            # badannya miring nempel pinggir layar, kepala di atas
            self.state = 6
            manjat = self.climbing_left if self.target_pinggir == 0 else self.climbing_right
            self.frame = manjat[(self.tick // 3) % len(manjat)]
            self.y -= 3
            if self.y <= 0:
                self.y = 0
                self.fase_manjat = "nongkrong"
                self.timer_manjat = 60  # nongkrong di atas sekitar 3 detik

        elif self.fase_manjat == "nongkrong":
            self.state = 6
            self.frame = self.climbing_left[0] if self.target_pinggir == 0 else self.climbing_right[0]
            self.timer_manjat -= 1
            if self.timer_manjat <= 0:
                self.fase_manjat = "loncat"  # loncat turun, bukan manjat mundur
                self.loncat_vx = 5 if self.target_pinggir == 0 else -5
                self.loncat_vy = -5

        elif self.fase_manjat == "loncat":
            self.state = 7
            self.frame_jalan(self.loncat_vx >= 0)
            self.state = 7
            self.x += self.loncat_vx
            self.y += round(self.loncat_vy)
            self.loncat_vy = min(22, self.loncat_vy + 2.2)  # gravitasi
            if self.y >= bawah:
                self.y = bawah
                self.fase_manjat = "mendarat"
                self.timer_manjat = 10

        elif self.fase_manjat == "mendarat":
            self.state = 0
            self.frame = self.idle[0]
            self.timer_manjat -= 1
            if self.timer_manjat <= 0:
                self.manjat = False
                self.bosan_timer = 0
                self.event_number = randint(1, 11)
                self.i_frame = 0

    def gambar(self):
        c = self.canvas
        c.delete("all")
        tengah = self.lebar / 2

        if self.boker:
            # gundukan tanah sama eeknya di samping kucing
            ex = tengah + self.arah_jalan * 20
            ey = self.tinggi - 8
            c.create_oval(ex - 9, ey - 3, ex + 9, ey + 2, fill="#92400e", outline="")
            if self.fase_boker == "jongkok":
                besar = 1 - self.timer_boker / 50  # eeknya nongol pelan-pelan
            elif self.fase_boker == "nutup":
                besar = self.timer_boker / 40  # ketutup tanah lagi
            else:
                besar = 0
            if besar > 0.15:
                w = 6 * besar
                c.create_oval(ex - w, ey - 4, ex + w, ey + 1, fill="#78350f", outline="#451a03")
                c.create_oval(ex - w * 0.65, ey - 8, ex + w * 0.65, ey - 3,
                              fill="#92400e", outline="#451a03")
                c.create_oval(ex - 2, ey - 11, ex + 2, ey - 7, fill="#78350f", outline="#451a03")
                for i in (-5, 0, 5):  # bau-baunya
                    goyang = 2 if (self.tick // 4 + i) % 2 == 0 else -2
                    c.create_line(ex + i, ey - 13, ex + i + goyang, ey - 18,
                                  fill="#84cc16", width=1)

        if self.kardus and self.fase_kardus == "nongol":
            # dinding belakang kardus, digambar sebelum kucingnya
            c.create_polygon(tengah - 26, self.tinggi - 18, tengah - 18, self.tinggi - 30,
                             tengah + 18, self.tinggi - 30, tengah + 26, self.tinggi - 18,
                             fill="#92400e", outline="#78350f")
            c.create_oval(tengah - 20, self.tinggi - 34, tengah + 20, self.tinggi - 22,
                          fill="#451a03", outline="")

        c.create_image(tengah, self.tinggi - 10 + self.geser_y, image=self.frame, anchor="s")

        if self.kardus and self.fase_kardus == "nongol":
            # dinding depan nutupin badannya, jadi kelihatan di dalam kardus
            c.create_rectangle(tengah - 26, self.tinggi - 20, tengah + 26, self.tinggi,
                               fill="#d97706", outline="#78350f")
            c.create_line(tengah, self.tinggi - 20, tengah, self.tinggi, fill="#92400e")
            c.create_polygon(tengah - 26, self.tinggi - 20, tengah - 32, self.tinggi - 27,
                             tengah - 20, self.tinggi - 27, tengah - 14, self.tinggi - 20,
                             fill="#b45309", outline="#78350f")
            c.create_polygon(tengah + 26, self.tinggi - 20, tengah + 32, self.tinggi - 27,
                             tengah + 20, self.tinggi - 27, tengah + 14, self.tinggi - 20,
                             fill="#b45309", outline="#78350f")
            for dx in (-12, 4):  # kaki depan nyangkut di bibir kardus
                c.create_oval(tengah + dx, self.tinggi - 24, tengah + dx + 8, self.tinggi - 16,
                              fill="#ffedd5", outline="#9a3412")
                c.create_line(tengah + dx + 4, self.tinggi - 19,
                              tengah + dx + 4, self.tinggi - 16, fill="#9a3412")

        sisa_tanah = []  # tanah yang beterbangan pas garuk-garuk
        for t in self.tanah:
            t["x"] += t["vx"]
            t["y"] += t["vy"]
            t["vy"] += 0.5
            t["umur"] -= 1
            if t["umur"] > 0:
                sisa_tanah.append(t)
                c.create_rectangle(t["x"], t["y"], t["x"] + 2, t["y"] + 2,
                                   fill="#92400e", outline="")
        self.tanah = sisa_tanah

        sisa = []  # hati pas dielus
        for p in self.partikel:
            p["y"] -= p["naik"]
            p["umur"] -= 1
            if p["umur"] > 0:
                sisa.append(p)
                c.create_text(p["x"], p["y"], text="♥", fill="#f472b6", font=("Segoe UI", 11))
        self.partikel = sisa

    def mulai_klik(self, event):
        self.manjat = False
        self.boker = False
        self.kardus = False
        self.geser_y = 0
        if self.kardus_window is not None:
            self.kardus_window.withdraw()
        self.bosan_timer = 0
        self.drag_x, self.drag_y = event.x, event.y
        self.sedang_drag = False

    def drag(self, event):
        if abs(event.x - self.drag_x) > 4 or abs(event.y - self.drag_y) > 4:
            self.sedang_drag = True
        if self.sedang_drag:
            self.x = self.window.winfo_pointerx() - self.drag_x
            self.y = self.window.winfo_pointery() - self.drag_y
            self.window.geometry(f"+{self.x}+{self.y}")

    def lepas_klik(self, event):
        if self.sedang_drag:
            self.sedang_drag = False
            if not self.main_cursor and self.y < self.work_height - self.tinggi:
                self.jatuh = True  # dilepas di udara, jatuh ke bawah
                self.jatuh_vy = 0
        else:
            self.elus()

    def tampil_menu(self, event):
        self.skin_list = cari_skin()  # siapa tau baru nambah folder skin
        menu = Menu(self.window, tearoff=0)
        label_main = "Ajak main dengan cursor"
        if self.main_cursor:
            label_main += " ✓"
        menu.add_command(label=label_main, command=self.toggle_main)
        menu.add_command(label="Lempar bola benang 🧶", command=self.lempar_bola)
        menu.add_separator()

        menu_skin = Menu(menu, tearoff=0)
        for skin in self.skin_list:
            label = skin.replace("-", " ").replace("_", " ").title()
            if skin == self.data["skin"]:
                label += " ✓"
            menu_skin.add_command(label=label, command=lambda skin=skin: self.ganti_skin(skin))
        menu_skin.add_separator()
        menu_skin.add_command(label="Buka folder skin", command=self.buka_folder_skin)
        menu.add_cascade(label="Ganti kucing 🐱", menu=menu_skin)

        menu.add_command(label="Ganti nama", command=self.ganti_nama)
        menu.tk_popup(event.x_root, event.y_root)

    def toggle_main(self):
        self.main_cursor = not self.main_cursor
        self.bosan_timer = 0
        self.diam_timer = 0
        if self.main_cursor:
            self.manjat = False
            if self.lagi_tidur():
                self.bangun()
            self.event_number = 1
            self.i_frame = 0

    def ganti_skin(self, skin):
        self.data["skin"] = skin
        self.load_frames()
        self.i_frame = 0
        save_data(self.data)

    def buka_folder_skin(self):
        try:
            os.startfile(ASSETS)  # windows
        except:
            messagebox.showinfo("Folder skin", ASSETS, parent=self.window)

    def ganti_nama(self):
        nama = simpledialog.askstring("Ganti nama", "Nama kucingnya jadi apa?",
                                      initialvalue=self.data["nama"], parent=self.window)
        if nama and nama.strip():
            self.data["nama"] = nama.strip()[:20]
            save_data(self.data)

    def lagi_tidur(self):
        return self.state in (1, 2)

    def elus(self):
        self.bosan_timer = 0
        if self.lagi_tidur():
            self.bangun()  # diklik pas tidur langsung bangun
            return
        self.klik_terakhir = [t for t in self.klik_terakhir if self.tick - t < 100]
        self.klik_terakhir.append(self.tick)
        if len(self.klik_terakhir) >= 6:  # diklik 6x dalam 5 detik, dia kesel
            self.klik_terakhir = []
            self.marah_sampai = self.tick + 40
            return
        for _ in range(4):
            self.partikel.append({
                "x": self.lebar / 2 + random.randint(-16, 16),
                "y": self.tinggi - 34 + random.randint(-6, 6),
                "naik": random.uniform(0.7, 1.4),
                "umur": random.randint(20, 35),
            })

    def keluar(self, event=None):
        save_data(self.data)
        self.window.destroy()

    def mulai_tidur(self):
        self.event_number = 12
        self.i_frame = 0
        self.timer_tidur = 1200  # tidur sekitar 1 menit
        self.bosan_timer = 0

    def bangun(self):
        self.event_number = 26
        self.i_frame = 0
        self.diam_timer = 0
        self.timer_bangun = 0
        self.timer_tidur = 0

    def pasang_autostart(self):
        # autostart selalu nyala, tiap pet jalan file startup-nya dipasang lagi
        if not os.environ.get("APPDATA"):
            return
        try:
            folder = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows",
                                  "Start Menu", "Programs", "Startup")
            os.makedirs(folder, exist_ok=True)
            isi = '@echo off\nstart "" pythonw "{}"\n'.format(os.path.join(FOLDER, "main.py"))
            open(os.path.join(folder, "DesktopCat.bat"), "w", encoding="utf-8").write(isi)
        except:
            pass


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cek":
        assert "cream" in cari_skin()
        print("aman, skin ketemu:", ", ".join(cari_skin()))
    else:
        ket = Ket()
