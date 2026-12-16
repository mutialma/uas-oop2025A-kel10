# NETWATCH: Operation Blackout

**NETWATCH: Operation Blackout** adalah game edukasi simulasi keamanan siber (*cybersecurity*) berbasis desktop yang dikembangkan menggunakan **Python**, **Tkinter / CustomTkinter**, dan **PostgreSQL** dengan pendekatan **Object-Oriented Programming (OOP)**.

Proyek ini dibuat sebagai tugas akhir mata kuliah **Pemrograman Berbasis Objek (PBO)** — Kelompok 10 UNESA.

---

## Deskripsi Aplikasi & Mode Permainan

NETWATCH menghadirkan simulasi penanganan insiden keamanan jaringan dalam dua mode utama yang dapat dipilih dan diganti kapan saja:

1. **Mode Defend (Blue Team · Kampanye 30 Hari)**
   - Pemain berperan sebagai *Lead Defender* di Security Operations Center (SOC) kota fiktif **Arunika** yang menjaga layanan publik **Arunika Grid** (*Portal Warga*, *DB Kependudukan*, dan *Lampu Lalu Lintas*) selama **30 hari** (10 bab kurikulum).
   - Menghadapi serangan *port scanning*, *brute force*, dan *DDoS* serta trafik warga yang sah. Pemain harus menganalisis alert sebelum memblokir agar kepercayaan warga tetap terjaga, meng-upgrade pertahanan (*Firewall*, *Rate Limiter*, *IDS*, *Auto-Block*), mengambil keputusan cerita, menjawab kuis, dan menyelesaikan **Misi Terminal Linux**.

2. **Mode Attack (Capture The Flag · 30 Kota Target)**
   - Pemain menaklukkan **30 kota berbeda** dengan **10 topik materi** dan **4 tingkat kesulitan** (*Mudah*, *Menengah*, *Sulit*, *Ahli*) untuk menemukan dan mengirimkan `FLAG{...}` tiap kota.
   - Dilengkapi peta kota isometrik 3D interaktif serta *workbench* investigasi **5 tab**: **Terminal**, **Web Inspector** (URL, HTTP Header, HTML Source), **File & Log Explorer**, **Foto / EXIF & Stego Inspector**, dan **Decoder** (*Base64*, *Hex*, *ROT13*, *SHA-256*).

### Fitur Utama

- **Dua Mode Permainan (Defend & Attack):** menu pemilihan mode setelah login serta tombol *Ganti Mode* langsung dari dashboard.
- **Simulasi Serangan & Pertahanan Adaptif (30 Hari):** strategi MANTIS menyesuaikan komposisi serangan berdasarkan celah mitigasi pertahanan pemain.
- **Misi Terminal & CTF Multi-Tahap:** latihan command Linux tervalidasi lengkap dengan batas maksimal 2x hint, bonus credits, dan *Review Materi*.
- **Peta Kota Isometrik 3D Responsif:** visualisasi jaringan *Arunika Grid* (Mode Defend) dan kota target (Mode Attack) dengan animasi paket, laser, serta bar HP node.
- **Karakter & Audio Prosedural Asinkron:** potret karakter (*Sasha*, *Pak Darma*, *MANTIS*) serta efek suara WAV prosedural yang berjalan di *background thread* tanpa membebani UI.
- **Akun PostgreSQL, Session Cache & Riwayat:** autentikasi pengguna di PostgreSQL, cache sesi login otomatis selama belum logout, mode *Tamu* tanpa simpanan permanen, serta menu *Riwayat Permainan* dan *Pilih Level*.

---

## Teknologi

- **Python 3.10+** sebagai bahasa pemrograman utama.
- **Tkinter & CustomTkinter** untuk antarmuka desktop gelap modern.
- **PostgreSQL (`psycopg2-binary`)** untuk penyimpanan akun login & register.
- **JSON / SQLite** untuk penyimpanan konten permainan dan progres per user.
- **unittest / pytest** untuk pengujian unit dan integrasi logika inti.

---

## Struktur Direktori

```text
uas-oop2025A-kel10/
├── Backend/
│   ├── AI/
│   │   ├── strategy.py
│   │   └── waves.py
│   ├── Controller/
│   │   ├── analytics.py
│   │   ├── attack_mode.py
│   │   ├── campaign.py
│   │   ├── detector.py
│   │   ├── quests.py
│   │   ├── scoring.py
│   │   └── session.py
│   ├── Database/
│   │   └── data/
│   │       ├── content/
│   │       │   ├── attack_cities.json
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
│   │   ├── character.py
│   │   ├── sound.py
│   │   └── theme.py
│   ├── Page/
│   │   ├── panels/
│   │   │   ├── attack_map.py
│   │   │   ├── base.py
│   │   │   ├── hud.py
│   │   │   ├── map_canvas.py
│   │   │   ├── missions.py
│   │   │   ├── shop.py
│   │   │   ├── threat_feed.py
│   │   │   └── timeline.py
│   │   ├── app.py
│   │   ├── attack_app.py
│   │   ├── controller.py
│   │   ├── login_window.py
│   │   └── mode_select.py
│   ├── exceptions.py
│   └── main.py
├── Test/
│   └── test_core.py
├── UML/
│   └── 00-paket .. 07-gui (.puml / .png / .svg)
├── .env.example
├── .gitignore
└── README.md
```

---

## Penjelasan Fungsi Folder & File

### 1. `Backend/Model/` — Model Domain
| Berkas | Fungsi |
| :--- | :--- |
| `events.py` | Mendefinisikan event trafik warga & serangan (*Scan*, *Brute*, *DDoS*), termasuk perhitungan dampak kerusakan. |
| `services.py` | Merepresentasikan layanan publik (`ServiceNode`, `CityNetwork`) dan kondisi uptime jaringan. |
| `defenses.py` | Mendefinisikan perangkat pertahanan (`Firewall`, `RateLimiter`, `IDS`, `AutoBlock`, `DefenseManager`), biaya upgrade, dan mitigasi. |
| `treasury.py` | Mengelola saldo *Security Credits* (penambahan, pengeluaran, validasi kecukupan saldo). |

### 2. `Backend/Controller/` — Logika Permainan
| Berkas | Fungsi |
| :--- | :--- |
| `session.py` | `GameSession`: pengatur utama Mode Defend (siklus harian 30 hari, event, pertahanan, misi terminal, kuis, dan pencatatan riwayat). |
| `attack_mode.py` | Engine Mode Attack CTF (`AttackCity`, `AttackCitySession`, `WebPage`, `PhotoArtifact`, dan utilitas *Decoder*) untuk 30 kota target. |
| `campaign.py` | Mengelola hari kampanye (1–30), perolehan bintang, dan kecenderungan keputusan pemain (*Sasha* vs *Pak Darma*). |
| `detector.py` | `ThreatDetector`: mengatur deteksi event berdasarkan level IDS dan pengelolaan daftar alert. |
| `analytics.py` | `AnalyticsRecorder`: mencatat statistik serangan, uptime, trust, serta insight evaluasi harian. |
| `quests.py` | Menyusun objektif harian dan tantangan opsional beserta syarat pencapaiannya. |
| `scoring.py` | Menghitung skor keamanan, jumlah bintang, dan indeks ending cerita. |

### 3. `Backend/AI/` — Strategi & Gelombang Serangan
| Berkas | Fungsi |
| :--- | :--- |
| `waves.py` | `WaveGenerator`: membentuk jadwal gelombang event harian (30 detik), durasi, IP, dan tingkat keyakinan. |
| `strategy.py` | Pola strategi `RandomStrategy`, `KillChainStrategy`, dan `AdaptiveStrategy` melalui abstraksi `MantisStrategy`. |

### 4. `Backend/Terminal/` — Sistem Misi Terminal
| Berkas | Fungsi |
| :--- | :--- |
| `mission.py` | Dataclass `TerminalMission` dan `TerminalStep` untuk struktur langkah misi Linux. |
| `session.py` | `TerminalSession`: mengelola sesi terminal, maksimal 2x hint, skip, status selesai, dan bonus credits (40 / 20 / 0). |
| `validators.py` | Normalisasi input dan validasi command Linux (`normalize`, `build_validator`). |

### 5. `Backend/Database/data/` — Data Konten & Repository
| Berkas | Fungsi |
| :--- | :--- |
| `content_repository.py` | Membaca dan memvalidasi seluruh konten 30 hari dari berkas JSON (`DAYS = 30`). |
| `repository.py` | Abstraksi `SaveRepository` dengan implementasi `JsonSaveRepository`, `SqliteSaveRepository`, dan `MemorySaveRepository` (mode Tamu) untuk campaign, bintang, riwayat, dan flag Attack. |
| `content/*.json` | Data konten JSON: `chapters.json`, `story.json`, `decisions.json`, `daily_quests.json`, `challenges.json`, `quizzes.json`, `terminal_missions.json`, `endings.json`, dan `attack_cities.json` (30 kota CTF). |

### 6. `Backend/auth/` — Autentikasi Pengguna
| Berkas | Fungsi |
| :--- | :--- |
| `account.py` | Dataclass `Account` (username, salt, password hash, dan `save_name`). |
| `hasher.py` | `PasswordHasher`: pembuatan salt acak, hashing, dan verifikasi kata sandi (PBKDF2). |
| `service.py` | `AuthService`: validasi registrasi, login, dan pencarian akun (`find_account`) untuk restore sesi. |
| `store.py` | Interface `AccountStore` dengan implementasi `PostgresAccountStore` (PostgreSQL utama) dan `SqliteAccountStore` (untuk unit test). |

### 7. `Frontend/` — Antarmuka Pengguna (CustomTkinter)
| Berkas / Folder | Fungsi |
| :--- | :--- |
| `main.py` | Titik masuk aplikasi: memuat `.env`, menghubungkan auth PostgreSQL, mengecek cache sesi login, dan mengatur perpindahan antar halaman. |
| `exceptions.py` | Hierarki exception khusus aplikasi (`NetwatchError`, `InvalidActionError`, `AuthError`, `SaveFileError`, dll.). |
| `Layout/theme.py` | Palet warna gelap SOC, tipografi, tombol `SmoothButton`, `maximize_window()`, dan `destroy_clean()`. |
| `Layout/sound.py` | `SoundManager`: efek suara WAV prosedural & BGM ambient yang berjalan asinkron di *background thread*. |
| `Layout/character.py` | Widget potret vektor `CharacterAvatar` dan spanduk dialog `CharacterBanner` (*Sasha*, *Pak Darma*, *MANTIS*). |
| `Page/login_window.py` | Layar Masuk/Daftar dengan animasi jaringan `HeroCanvas`, pengukur kekuatan sandi, dan opsi Tamu. |
| `Page/mode_select.py` | Menu pilihan **Mode Defend (30 Hari)** atau **Mode Attack (30 Kota CTF)** beserta ringkasan progres. |
| `Page/app.py` | Tata letak utama Mode Defend (`NetwatchApp`). |
| `Page/controller.py` | `GameController`: penghubung `GameSession` dengan `NetwatchApp`, loop tick, dialog, dan aksi pemain. |
| `Page/attack_app.py` | Dashboard Mode Attack (`AttackApp`): daftar 30 kota berfilter, peta target isometrik, checklist misi, *workbench* 5 tab (*Terminal, Web, File, Foto, Decoder*), dan *Submit Flag*. |
| `Page/panels/` | Komponen panel: `base.py`, `hud.py`, `map_canvas.py` (peta Defend), `attack_map.py` (peta Attack), `missions.py`, `threat_feed.py`, `shop.py`, dan `timeline.py`. |
| `Dialogs/` | Dialog modal: `base.py`, `briefing.py`, `story.py`, `terminal_dialog.py`, `debrief.py`, `recap.py`, dan `result.py` (`FailDialog`, `EndingDialog`, `LevelMenuDialog`, `HistoryDialog`). |

### 8. `Test/` & `UML/`
- `Test/test_core.py`: suite pengujian otomatis (16 test) untuk model, pertahanan, terminal, simulasi 30 hari, strategi adaptif, autentikasi, dan seluruh 30 kota Mode Attack.
- `UML/`: diagram arsitektur OOP (`00-paket` hingga `07-gui`) dalam format `.puml`, `.png`, dan `.svg`.

---

## Alur Kerja Singkat Aplikasi

1. Aplikasi dijalankan melalui `Frontend/main.py` (memuat `.env` dan mengecek cache sesi login).
2. Jika belum ada sesi aktif, pengguna masuk melalui `LoginWindow` (login, daftar ke PostgreSQL, atau masuk sebagai Tamu).
3. Pengguna memilih **Mode Defend** atau **Mode Attack** pada `ModeSelectWindow`.
4. Di **Mode Defend**, `GameController` menjalankan simulasi harian 30 detik bersama `GameSession`, `WaveGenerator`, `ThreatDetector`, misi terminal, serta evaluasi debrief & kuis.
5. Di **Mode Attack**, `AttackApp` menjalankan investigasi multi-tahap (*Web*, *File*, *Foto/EXIF*, *Decoder*, *Terminal*) pada 30 kota target hingga pemain merebut `FLAG{...}`.
6. Progres user tersimpan otomatis melalui `SaveRepository` (sedangkan mode Tamu memakai `MemorySaveRepository` sementara).

---

## Persiapan & Menjalankan Aplikasi

### 1. Instalasi Dependensi
```bash
pip install customtkinter python-dotenv psycopg2-binary pytest
```

### 2. Konfigurasi `.env`
Salin `.env.example` menjadi `.env` di root proyek dan sesuaikan kredensial PostgreSQL Anda (jangan commit file `.env` ke repository):

```env
PGHOST=localhost
PGPORT=5432
PGDATABASE=netwatch
PGUSER=postgres
PGPASSWORD=password_anda
```

### 3. Menjalankan Aplikasi
```bash
python -m Frontend.main
```
Opsi CLI tambahan:
- `--sqlite`: simpan progres permainan ke SQLite (default: JSON di `~/.netwatch/users/`).
- `--pg-dsn "postgresql://user:pass@localhost:5432/netwatch"`: override DSN PostgreSQL.
- `--save-dir <path>`: ubah direktori penyimpanan lokal.

### 4. Menjalankan Pengujian
```bash
python -m pytest Test/test_core.py
# atau menggunakan unittest bawaan:
python -m unittest discover -s Test -v
```

---

## Konsep OOP & Design Pattern

- **Encapsulation:** atribut internal dikelola lewat properti dan method (`Treasury`, `ServiceNode`, `Defense`).
- **Inheritance:** kelas pertahanan mewarisi `Defense`; jenis event mewarisi kelas dasar event; panel mewarisi `Panel`.
- **Polymorphism:** method `mitigation()` pada tiap pertahanan dan `assign()` pada tiap strategi MANTIS.
- **Abstraction:** kelas abstrak `Defense`, `MantisStrategy`, `AccountStore`, dan `SaveRepository`.
- **Strategy Pattern:** pemilihan strategi MANTIS (`RandomStrategy`, `KillChainStrategy`, `AdaptiveStrategy`).
- **Repository Pattern:** pemisahan akses data konten (`ContentRepository`), akun (`AccountStore`), dan simpanan (`SaveRepository`).
- **Pemisahan Model–View–Controller:** `GameSession`/`AttackCitySession` (Model), komponen `Frontend` (View), dan `GameController` (Controller).

---

## Tim Pengembang

- **Yoga Candra Putra** — `25032014053`
- **Mutia Alma Sovia** — `25032014058`
