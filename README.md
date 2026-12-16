# NETWATCH: Operation Blackout

**NETWATCH** adalah simulator pertahanan jaringan berbasis cerita yang dikembangkan menggunakan Python dan pendekatan Object-Oriented Programming (OOP). Pemain berperan sebagai *Lead Defender* di Security Operations Center (SOC) kota fiktif Arunika. Tugas pemain adalah menjaga layanan publik dalam Arunika Grid dari berbagai ancaman jaringan, sambil mempertimbangkan keterbatasan anggaran, keandalan layanan, dan kepercayaan warga.

Proyek ini dibuat sebagai tugas akhir mata kuliah **Pemrograman Berbasis Objek**.

## Deskripsi Aplikasi

NETWATCH menghadirkan simulasi penanganan insiden keamanan jaringan dalam lingkungan permainan desktop. Pemain akan menghadapi beberapa jenis aktivitas jaringan, seperti *port scanning*, *brute force*, dan *Distributed Denial of Service* (DDoS), serta trafik warga yang sah. Tidak semua peringatan merupakan serangan, sehingga pemain perlu menganalisis alert sebelum mengambil tindakan. Pemblokiran trafik yang sah dapat menurunkan kepercayaan warga, sedangkan keterlambatan menangani serangan dapat mengganggu layanan.

Selain menangani alert, pemain dapat meningkatkan perangkat pertahanan, menyelesaikan misi berbasis command terminal, mengikuti objektif harian, dan mengevaluasi performa melalui analitik pada akhir hari. Sistem kampanye, cerita, keputusan, dan tantangan disimpan sebagai bagian dari pengalaman permainan.

### Fitur Utama

- **Simulasi serangan jaringan:** menghadapi port scanning, brute force, dan DDoS yang menargetkan layanan publik.
- **Deteksi ancaman:** IDS menentukan kemungkinan suatu aktivitas terdeteksi dan ditampilkan sebagai alert.
- **Pengelolaan pertahanan:** meningkatkan Firewall, Rate Limiter, IDS, dan Auto-Block menggunakan anggaran yang tersedia.
- **Investigasi dan pemblokiran:** memeriksa bukti aktivitas jaringan sebelum menentukan tindakan.
- **Strategi adaptif MANTIS:** strategi lawan dapat menyesuaikan komposisi serangan berdasarkan tingkat mitigasi pertahanan.
- **Misi terminal:** menyelesaikan latihan command yang divalidasi oleh sistem, dilengkapi petunjuk dan fitur review.
- **Kampanye dan keputusan cerita:** mengikuti alur cerita, memilih keputusan, serta menyelesaikan misi dan tantangan harian.
- **Analitik dan evaluasi:** melihat statistik serangan, pemblokiran, kerusakan, uptime, kepercayaan, dan hasil harian.
- **Akun dan penyimpanan progres:** menyediakan autentikasi pengguna serta pilihan penyimpanan progres.

## Teknologi

- **Python** sebagai bahasa pemrograman utama.
- **Tkinter dan CustomTkinter** untuk antarmuka desktop.
- **JSON** untuk menyimpan konten cerita, kuis, tantangan, dan misi.
- **JSON atau SQLite** untuk penyimpanan progres permainan.
- **PostgreSQL** sebagai opsi penyimpanan akun pengguna.
- **unittest** untuk pengujian unit dan integrasi logika inti.

## Struktur Direktori

```text
uas-oop2025A-kel10/
├── Backend/
│   ├── AI/
│   │   ├── strategy.py
│   │   └── waves.py
│   ├── Controller/
│   │   ├── analytics.py
│   │   ├── campaign.py
│   │   ├── detector.py
│   │   ├── quests.py
│   │   ├── scoring.py
│   │   └── session.py
│   ├── Database/
│   │   └── data/
│   │       ├── content/
│   │       │   ├── challenges.json
│   │       │   ├── chapters.json
│   │       │   ├── daily_quests.json
│   │       │   ├── decisions.json
│   │       │   ├── endings.json
│   │       │   ├── quizzes.json
│   │       │   ├── story.json
│   │       │   └── terminal_missions.json
│   │       ├── content_repository.py
│   │       └── repository.py
│   ├── Model/
│   │   ├── defenses.py
│   │   ├── events.py
│   │   ├── services.py
│   │   └── treasury.py
│   ├── Terminal/
│   │   ├── mission.py
│   │   ├── session.py
│   │   └── validators.py
│   └── auth/
│       ├── account.py
│       ├── hasher.py
│       ├── service.py
│       └── store.py
├── Frontend/
│   ├── Dialogs/
│   │   ├── base.py
│   │   ├── briefing.py
│   │   ├── debrief.py
│   │   ├── recap.py
│   │   ├── result.py
│   │   ├── story.py
│   │   └── terminal_dialog.py
│   ├── Layout/
│   │   ├── sound.py
│   │   └── theme.py
│   ├── Page/
│   │   ├── panels/
│   │   │   ├── base.py
│   │   │   ├── hud.py
│   │   │   ├── map_canvas.py
│   │   │   ├── missions.py
│   │   │   ├── shop.py
│   │   │   ├── threat_feed.py
│   │   │   └── timeline.py
│   │   ├── app.py
│   │   ├── controller.py
│   │   └── login_window.py
│   ├── exceptions.py
│   └── main.py
├── Test/
│   └── test_core.py
├── UML/
│   ├── 00-paket.puml / .png / .svg
│   ├── 01-domain.puml / .png / .svg
│   ├── 02-pertahanan.puml / .png / .svg
│   ├── 03-engine.puml / .png / .svg
│   ├── 04-mantis-ai.puml / .png / .svg
│   ├── 05-terminal.puml / .png / .svg
│   ├── 06-data-exception.puml / .png / .svg
│   └── 07-gui.puml / .png / .svg
├── .env.example
├── .gitignore
└── README.md
```

## Penjelasan Struktur Kode

### 1. `Backend/Model/` — Model Domain

Berisi objek inti yang merepresentasikan entitas dalam simulasi.

| Berkas | Tanggung jawab |
|---|---|
| `events.py` | Mendefinisikan event trafik dan serangan, termasuk karakteristik serta perhitungan dampak serangan. |
| `services.py` | Merepresentasikan layanan publik pada jaringan dan kondisi kesehatannya. |
| `defenses.py` | Mendefinisikan perangkat pertahanan, level peningkatan, dan kemampuan mitigasi serangan. |
| `treasury.py` | Mengelola saldo anggaran, penambahan saldo, dan pengeluaran untuk peningkatan pertahanan. |

### 2. `Backend/Controller/` — Logika Permainan

Mengatur jalannya simulasi dan menghubungkan objek-objek domain.

| Berkas | Tanggung jawab |
|---|---|
| `session.py` | Kelas utama `GameSession` yang mengatur fase permainan, siklus harian, event, pertahanan, dan interaksi komponen. |
| `campaign.py` | Mengelola hari kampanye, bintang, keputusan, dan kecenderungan pilihan pemain. |
| `detector.py` | Mengatur proses deteksi event dan pengelolaan daftar alert. |
| `analytics.py` | Mencatat aktivitas dan menghasilkan statistik serta wawasan evaluasi harian. |
| `quests.py` | Menyusun objektif harian dan tantangan opsional beserta syarat pencapaiannya. |
| `scoring.py` | Menghitung skor, bintang, dan indeks akhir cerita. |

### 3. `Backend/AI/` — Strategi dan Gelombang Serangan

Mengatur pembentukan jadwal serangan dan variasi strategi MANTIS.

| Berkas | Tanggung jawab |
|---|---|
| `waves.py` | Membentuk jadwal gelombang event, waktu kemunculan, durasi, alamat IP, dan tingkat keyakinan. |
| `strategy.py` | Mendefinisikan pola strategi `RandomStrategy`, `KillChainStrategy`, dan `AdaptiveStrategy` melalui abstraksi `MantisStrategy`. |

Strategi adaptif menggunakan informasi tingkat mitigasi pertahanan untuk menentukan jenis serangan yang lebih berpeluang mengeksploitasi kelemahan sistem.

### 4. `Backend/Terminal/` — Sistem Misi Terminal

Menyediakan latihan command terminal yang menjadi bagian dari permainan.

| Berkas | Tanggung jawab |
|---|---|
| `mission.py` | Mendefinisikan struktur misi dan langkah-langkah yang harus diselesaikan. |
| `session.py` | Mengelola sesi misi, jawaban pemain, petunjuk, skip, status penyelesaian, dan bonus. |
| `validators.py` | Menormalisasi input dan memvalidasi command yang dimasukkan pemain. |

### 5. `Backend/Database/data/` — Data dan Repository

Memisahkan data konten dari logika program.

- `content/` menyimpan data permainan dalam format JSON, seperti cerita, bab, kuis, keputusan, ending, tantangan, misi terminal, dan objektif harian.
- `content_repository.py` membaca serta memvalidasi konten JSON agar dapat digunakan oleh sistem permainan.
- `repository.py` menyediakan abstraksi penyimpanan progres dengan implementasi berbasis JSON, SQLite, dan penyimpanan memori.

### 6. `Backend/auth/` — Autentikasi Pengguna

Mengelola proses registrasi dan login.

| Berkas | Tanggung jawab |
|---|---|
| `account.py` | Merepresentasikan data akun pengguna. |
| `hasher.py` | Menangani pembuatan salt dan hash kata sandi serta verifikasi kata sandi. |
| `service.py` | Menjalankan validasi registrasi, login, dan pencarian akun. |
| `store.py` | Menyediakan abstraksi penyimpanan akun beserta implementasi penyimpanan SQLite dan PostgreSQL. |

### 7. `Frontend/` — Antarmuka Pengguna

Dibangun menggunakan Tkinter dan CustomTkinter.

- `main.py`: titik masuk aplikasi; memuat konfigurasi, autentikasi, repository, dan memulai alur aplikasi.
- `Page/app.py`: menyusun jendela utama permainan dan komponen antarmuka.
- `Page/controller.py`: menghubungkan `GameSession` dengan tampilan, menangani aksi pemain, dialog, dan pembaruan tampilan.
- `Page/login_window.py`: menyediakan antarmuka login dan registrasi.
- `Page/panels/`: berisi panel HUD, peta jaringan, misi, toko pertahanan, daftar ancaman, dan timeline.
- `Dialogs/`: berisi dialog briefing, cerita, terminal, debrief, hasil, rekap, dan dialog pendukung.
- `Layout/`: mengatur tema visual dan suara aplikasi.
- `exceptions.py`: mendefinisikan exception yang digunakan antarmodul.

### 8. `Test/` dan `UML/`

- `Test/test_core.py` berisi pengujian untuk model, pertahanan, terminal, simulasi kampanye, perhitungan skor, dan strategi adaptif.
- `UML/` menyimpan diagram paket dan class diagram dalam format PlantUML (`.puml`) serta hasil render PNG dan SVG.

## Alur Kerja Singkat Aplikasi

1. Aplikasi dijalankan melalui `Frontend/main.py`.
2. Pengguna melakukan login, registrasi, atau masuk sebagai tamu sesuai alur yang disediakan.
3. Sistem menyiapkan konten permainan, penyimpanan progres, dan objek `GameSession`.
4. `GameController` menghubungkan aksi pada antarmuka dengan logika permainan.
5. Saat hari dimulai, `GameSession` menjalankan simulasi event berdasarkan jadwal dari `WaveGenerator`.
6. `ThreatDetector` menentukan event yang muncul sebagai alert. Pemain dapat menginvestigasi atau memblokir ancaman, serta membeli peningkatan pertahanan.
7. Pada fase tertentu, pemain menyelesaikan misi terminal.
8. Setelah hari berakhir, sistem menghitung statistik, objektif, skor, dan hasil evaluasi.
9. Progres kampanye dapat disimpan melalui repository yang dipilih.

## Persiapan dan Menjalankan Aplikasi

### Prasyarat

- Python 3.10 atau lebih baru disarankan.
- pip.
- PostgreSQL hanya diperlukan jika menggunakan penyimpanan akun PostgreSQL.

### Instalasi

1. Clone repository dan masuk ke direktori proyek:

   ```bash
   git clone <URL-REPOSITORY>
   cd uas-oop2025A-kel10
   ```

2. Buat dan aktifkan virtual environment (opsional, tetapi disarankan):

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```bash
   .venv\Scripts\activate
   ```

   Linux/macOS:

   ```bash
   source .venv/bin/activate
   ```

3. Pasang dependensi yang digunakan aplikasi:

   ```bash
   pip install customtkinter python-dotenv psycopg2-binary
   ```

   `psycopg2-binary` diperlukan untuk koneksi akun PostgreSQL. Jika hanya menggunakan konfigurasi PostgreSQL bawaan aplikasi, pastikan server PostgreSQL sudah tersedia dan kredensialnya telah diatur.

### Menjalankan

Dari direktori utama proyek, jalankan:

```bash
python -m Frontend.main
```

Opsi yang tersedia:

```bash
python -m Frontend.main --help
```

- `--sqlite`: menggunakan SQLite untuk menyimpan progres permainan. Tanpa opsi ini, penyimpanan progres menggunakan JSON.
- `--pg-dsn`: menentukan DSN PostgreSQL untuk penyimpanan akun.
- `--save-dir`: menentukan direktori penyimpanan data lokal. Secara default menggunakan direktori `.netwatch` pada home pengguna.

Contoh menggunakan SQLite untuk progres:

```bash
python -m Frontend.main --sqlite
```

Contoh menggunakan PostgreSQL untuk akun:

```bash
python -m Frontend.main --pg-dsn "postgresql://username:password@localhost:5432/netwatch"
```

> Catatan: file `.env.example` dapat dijadikan acuan konfigurasi lingkungan. Jangan memasukkan kata sandi atau kredensial asli ke repository publik.

## Menjalankan Pengujian

Pengujian menggunakan modul bawaan `unittest`. Jalankan dari direktori utama proyek:

```bash
python -m unittest discover -s Test -v
```

## Konsep OOP dan Design Pattern

Implementasi proyek menerapkan sejumlah konsep OOP, antara lain:

- **Encapsulation:** atribut internal objek dikelola melalui properti dan method, misalnya pada `Treasury`, `ServiceNode`, dan `Defense`.
- **Inheritance:** kelas khusus mewarisi kelas dasar, misalnya jenis pertahanan mewarisi `Defense`, dan jenis event mewarisi kelas dasar event.
- **Polymorphism:** perilaku objek berbeda dijalankan melalui antarmuka yang sama, misalnya method `mitigation()` pada setiap jenis pertahanan dan `assign()` pada strategi MANTIS.
- **Abstraction:** kelas abstrak seperti `Defense`, `MantisStrategy`, dan repository mendefinisikan kontrak bagi implementasi turunannya.
- **Strategy Pattern:** pemilihan strategi MANTIS dipisahkan ke kelas strategi sehingga pendekatan serangan dapat diganti.
- **Repository Pattern:** akses data konten, akun, dan progres dipisahkan dari logika utama aplikasi.
- **Pemisahan Model–View–Controller:** `GameSession` mengelola model permainan, komponen `Frontend` menampilkan antarmuka, dan `GameController` mengatur interaksi keduanya.

## Tim Pengembang

- Yoga Candra Putra — 25032014053
- Mutia Alma Sovia — 25032014058
