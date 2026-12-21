# Desktop Cat 🐱

Kucing pixel kecil buat nemenin di desktop Windows. Dia jalan-jalan sendiri dari ujung desktop ke ujung desktop, bisa diajak main ngejar cursor, dan kalau kelamaan nggak diajak main dia bosan terus manjat pinggir layar. Kalau diklik terus-terusan dia bisa marah juga.

**[⬇️ Download DesktopCat.exe](https://github.com/dangxdl/desktop-cat/releases)** — nggak perlu install Python, klik 2x langsung jalan.

![Demo Desktop Cat](demo.gif)

Demo-nya di-zoom biar kelihatan, aslinya kucingnya kecil di bawah layar.

Project ini hasil recode dari Desktop-Cat punya **day** (lisensi MIT, lihat file `LICENSE`). Sprite kucing aslinya dari sana, terus kodenya ditulis ulang dan ditambahin fitur interaksi sama skin yang bisa diganti-ganti.

## Fitur

- Animasi idle, jalan kiri, jalan kanan, tidur, sama marah
- Background transparan dan selalu di atas aplikasi lain
- Menu **Ajak main dengan cursor** buat bikin dia ngejar mouse, berhenti di bawah cursor
- Kalau nggak diajak main sekitar 25 detik, dia bosan lalu manjat pinggir layar dengan badan miring nempel pinggirnya, nongkrong di atas, terus loncat ke bawah. Kadang dia malah ngintip dari pinggir layar, garuk-garuk tanah terus boker lalu ditutup lagi, atau masuk kardus terus kepalanya nongol.
- Klik buat ngelus
- Tiap 5 menit dia tidur sekitar 1 menit. Kalau lagi tidur, klik aja kucingnya buat bangunin lebih cepat
- Bisa digeser ke mana aja, pas diangkat kakinya goyang dan pas dilepas di udara dia jatuh
- Menu **Lempar bola benang** buat main bola, bolanya mantul dan dikejar kucingnya
- Habis bangun tidur dia stretching dulu
- Tiap 1 jam dia lompat-lompat kecil buat pengingat istirahat
- Klik kanan buat buka menu
- Ganti skin kucing dan nama
- Data kucing tersimpan otomatis
- Jalan sendiri pas Windows nyala (autostart selalu aktif)

## Skin kucing

Sudah ada 8 skin bawaan: cream, abu-abu, oranye, hitam, putih, coklat, tuxedo, dan nailong. Skin cream itu kucing aslinya yang punya project ini. Gantinya dari menu klik kanan → **Ganti kucing**.

Skin itu cuma folder gambar PNG di `assets/`. Jadi orang bisa bikin kucingnya sendiri:

1. Copy salah satu folder skin, misalnya `assets/abu-abu`, terus ganti namanya jadi nama kucing kamu.
2. Edit gambar PNG di dalamnya. Nama file dan ukurannya jangan diubah ya.
3. Klik kanan petnya, skin baru langsung muncul di menu **Ganti kucing**. Nggak perlu restart.

Kalau pakai versi `.exe`, bikin folder `assets` di sebelah `DesktopCat.exe`, terus taruh folder skin kamu di dalamnya. Menu **Ganti kucing → Buka folder skin** juga langsung membuka folder itu. Skin di sebelah exe tetap kebaca walaupun exe-nya ditutup dan dibuka lagi.

File gambar yang dipakai:

```text
idle1.png - idle4.png                 diam
walkingleft1.png - walkingleft4.png   jalan ke kiri
walkingright1.png - walkingright4.png jalan ke kanan
climbingleft1.png - climbingleft4.png manjat pinggir kiri (badannya miring, ukuran 64x72)
climbingright1.png - climbingright4.png manjat pinggir kanan (badannya miring, ukuran 64x72)
sleeping1.png - sleeping6.png         proses mau tidur
zzz1.png - zzz4.png                   lagi tidur
angry.png                             marah kalau diganggu terus
```

Ukuran tiap gambar `72x64` pixel (frame manjat `64x72`) dan backgroundnya transparan. Frame manjat boleh nggak ada, nanti dia pakai frame jalan.

## Cara jalanin

Paling gampang, nggak perlu install Python: download `DesktopCat.exe` dari halaman [Releases](https://github.com/dangxdl/desktop-cat/releases), terus klik 2x. Kucingnya langsung jalan dan bakal nyala sendiri tiap Windows nyala.

Kalau mau jalanin dari source, pastikan Python sudah terinstall, terus klik 2x:

```text
JALANKAN_PET.bat
```

Atau jalanin dari terminal:

```bash
python main.py
```

Kalau mau jadi `.exe` biar orang lain nggak perlu install Python, klik 2x `BUAT_EXE.bat`. Nanti `DesktopCat.exe`-nya muncul di folder `dist`, tinggal kirim file itu aja, gambar kucingnya udah nempel di dalam exe.

Nggak perlu `pip install` apa-apa. Kalau ada `pywin32`, kucingnya pakai area layar tanpa taskbar. Kalau nggak ada juga tetap jalan.

## Kontrol

| Aksi | Hasil |
| --- | --- |
| Klik kucing | Elus |
| Tahan dan geser | Pindahin kucing |
| Klik kanan | Buka menu |
| Klik tengah mouse | Tutup kucingnya |

Di menu klik kanan ada ajak main dengan cursor, lempar bola benang, ganti kucing, dan ganti nama.

## Data kucing

Skin dan nama tersimpan di `data_pet.json`. File itu dibuat otomatis pas pet pertama kali jalan dan memang nggak ikut ke GitHub, jadi data kucing tiap orang tetap punya masing-masing.

Kalau mau mulai dari awal lagi, tutup petnya terus hapus `data_pet.json`.

## Rencana berikutnya

- [ ] Suara meong kecil pas diklik
- [x] Bikin versi `.exe` biar nggak perlu install Python

## Lisensi

MIT. Sprite dan project aslinya dari Desktop-Cat punya day, recode dan fitur tambahannya bebas dipakai dan diubah.
