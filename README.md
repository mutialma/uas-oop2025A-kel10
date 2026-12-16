# NETWATCH: Operation Blackout (`uas-oop2025A-kel10`)

**Kelompok 10 — Pemrograman Berorientasi Objek (PBO) UNESA**
- **Yoga Candra Putra** — `25032014053`
- **Mutia Alma Sovia** — `25032014058`

---

## Tentang Game

**NETWATCH: Operation Blackout** adalah game edukasi simulasi keamanan siber (*cybersecurity*) berbasis desktop yang dibangun menggunakan **Python**, **CustomTkinter**, dan **PostgreSQL** dengan penerapan arsitektur **Object-Oriented Programming (OOP)**.

Pemain dapat memilih dua mode permainan utama:

1. **Mode Defend (Blue Team · Kampanye 30 Hari)**
   - Pemain berperan sebagai *Lead Defender* di Security Operations Center (SOC) **Kota Arunika** yang melindungi infrastruktur **Arunika Grid** (*Portal Warga*, *DB Kependudukan*, dan *Lampu Lalu Lintas*) dari serangan kelompok peretas adaptif **MANTIS** selama **30 hari** (10 bab kurikulum).
   - Pemain memantau *Threat Feed*, membedakan trafik warga vs serangan (*Port Scan*, *Brute Force*, *DDoS*), melakukan *Investigate* & *Block*, meng-upgrade pertahanan (*Firewall*, *Rate Limiter*, *IDS*, *Auto-Block*), mengambil keputusan cerita, menjawab kuis, serta menyelesaikan **Misi Terminal Linux** di tengah hari.

2. **Mode Attack (Capture The Flag · 30 Kota Target)**
   - Pemain menaklukkan **30 kota berbeda** dengan **10 topik materi** dan **4 tingkat kesulitan** (*Mudah*, *Menengah*, *Sulit*, *Ahli*) untuk menemukan dan mengirimkan `FLAG{...}` tiap kota.
   - Dilengkapi peta kota isometrik 3D interaktif serta *workbench* investigasi **5 tab**: **Terminal**, **Web Inspector** (URL, HTTP Header, HTML Source), **File & Log Explorer**, **Foto / EXIF & Stego Inspector**, dan **Decoder** (*Base64*, *Hex*, *ROT13*, *SHA-256*).

---

## Fitur Utama

- **Autentikasi PostgreSQL & Session Cache**: Login & register akun menggunakan PostgreSQL (`psycopg2-binary`) dengan hashing password PBKDF2-HMAC, cache sesi login otomatis (`active_session.txt`) selama belum logout, serta mode **Tamu** yang tidak menyimpan riwayat setelah logout.
- **Peta Kota Isometrik 3D Responsif**: Visualisasi jaringan Arunika Grid (Mode Defend) dan kota target (Mode Attack) dengan animasi paket serangan, laser pertahanan/serangan, serta status HP tiap node.
- **Riwayat Permainan & Pilih Level**: Menyimpan progres campaign, rekor bintang 30 hari, riwayat sesi bermain, dan progres 30 flag Mode Attack per user.
- **Karakter & Audio Prosedural Asinkron**: Avatar karakter (**Sasha**, **Pak Darma**, **MANTIS**) pada dialog & Misi Terminal, serta efek suara WAV prosedural yang berjalan di *background thread* agar UI tetap responsif.

---

## Cara Menjalankan

### 1. Prasyarat & Instalasi Dependensi
Pastikan **Python 3.11+** dan **PostgreSQL** sudah terpasang dan berjalan, lalu instal paket yang dibutuhkan:

```powershell
pip install customtkinter psycopg2-binary python-dotenv pytest
```

### 2. Konfigurasi Database PostgreSQL (`.env`)
Salin `.env.example` menjadi `.env` di root proyek, lalu sesuaikan dengan kredensial PostgreSQL Anda (pastikan database target, mis. `netwatch`, sudah dibuat; tabel `users` akan dibuat otomatis saat aplikasi dijalankan):

```env
PGHOST=localhost
PGPORT=5432
PGDATABASE=netwatch
PGUSER=postgres
PGPASSWORD=password_anda
```

### 3. Menjalankan Aplikasi
```powershell
python Frontend/main.py
```
Opsi CLI tambahan:
- `--sqlite` : menyimpan progres permainan lokal ke SQLite (default: JSON di `~/.netwatch/users/`).
- `--pg-dsn "..."` : override DSN PostgreSQL secara langsung.

### 4. Menjalankan Unit Test
```powershell
python -m pytest Test/test_core.py
```

---

## Struktur Folder & Fungsi Setiap File

### Root Proyek
| File / Folder | Fungsi |
| :--- | :--- |
| `.env.example` | Contoh konfigurasi variabel koneksi PostgreSQL (`PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`). |
| `.gitignore` | Daftar berkas yang diabaikan Git (`.env`, `__pycache__/`, `*.pyc`, `.pytest_cache/`) agar kredensial tidak ikut ter-push. |
| `README.md` | Dokumentasi utama proyek, cara instalasi, dan penjelasan struktur kode. |
| `Laporan Kemajuan NETWATCH kelompok 10.pdf` | Dokumen laporan kemajuan proyek UAS OOP Kelompok 10. |
| `NETWATCH_Proposal ide_OOP.docx` | Dokumen proposal ide dan rancangan awal proyek NETWATCH. |

---

### `Backend/` — Logika Bisnis, Domain Model, AI, Auth & Data
Seluruh modul di `Backend/` dipisahkan dari Tkinter/GUI sehingga dapat diuji secara independen.

#### `Backend/auth/` — Autentikasi Pemain
| File | Fungsi |
| :--- | :--- |
| `account.py` | Dataclass `Account` (username, salt, password_hash, dan `save_name`). |
| `hasher.py` | `PasswordHasher` untuk membuat salt acak dan melakukan hashing/verifikasi sandi aman (PBKDF2). |
| `store.py` | Interface abstrak `AccountStore` beserta implementasi `PostgresAccountStore` (PostgreSQL utama) dan `SqliteAccountStore` (untuk unit test). |
| `service.py` | `AuthService` yang mengatur validasi input registrasi, login, dan pencarian akun untuk restore sesi. |
| `__init__.py` | Ekspor publik modul autentikasi. |

#### `Backend/AI/` — AI Musuh (MANTIS) & Generator Gelombang
| File | Fungsi |
| :--- | :--- |
| `strategy.py` | Strategi adaptif MANTIS (`AdaptInfo`, `MantisStrategy`) yang membaca pertahanan pemain dan mengalihkan serangan ke celah terlemah. |
| `waves.py` | `WaveGenerator` untuk menyusun jadwal gelombang serangan (`DAY_LENGTH = 30` detik) per hari berdasarkan bab dan tingkat kesulitan. |
| `__init__.py` | Inisialisasi paket `Backend.AI`. |

#### `Backend/Controller/` — Mesin Permainan & Kontroler Logika
| File | Fungsi |
| :--- | :--- |
| `session.py` | `GameSession`: inti simulasi Mode Defend (tick per detik, pemblokiran, investigasi, upgrade pertahanan, misi terminal, kuis, dan pencatatan riwayat). |
| `attack_mode.py` | Engine Mode Attack CTF (`AttackCity`, `AttackCitySession`, `PhotoArtifact`, `WebPage`, serta utilitas *Decoder* Base64/Hex/ROT13/SHA-256) untuk 30 kota. |
| `campaign.py` | `Campaign`: melacak progres kampanye 30 hari, bintang per hari, dan kecenderungan keputusan pemain (*Sasha* vs *Pak Darma*). |
| `detector.py` | `ThreatDetector`: mengatur deteksi ancaman aktif berdasarkan level IDS dan jeda deteksi. |
| `analytics.py` | `AnalyticsRecorder`: merekam metrik uptime, kepercayaan publik, serangan terdeteksi/diblokir, dan menyusun ringkasan insight debrief. |
| `quests.py` | Pembangun misi harian (`build_daily`) dan tantangan opsional (`build_challenge`). |
| `scoring.py` | Perhitungan skor keamanan (`score`), jumlah bintang (`stars_for`), dan penentuan akhir cerita (`ending_index`). |
| `__init__.py` | Inisialisasi paket `Backend.Controller`. |

#### `Backend/Database/` — Repositori Simpanan & Konten JSON
| File | Fungsi |
| :--- | :--- |
| `data/repository.py` | Interface `SaveRepository` beserta implementasi `JsonSaveRepository`, `SqliteSaveRepository`, dan `MemorySaveRepository` (khusus mode Tamu) untuk menyimpan campaign, bintang, riwayat permainan, dan flag Mode Attack. |
| `data/content_repository.py` | `ContentRepository`: memuat dan memvalidasi seluruh konten 30 hari dari berkas JSON (`DAYS = 30`). |
| `data/content/chapters.json` | Data 10 bab kurikulum keamanan siber (nama bab, jenis serangan, materi briefing, dan konsep inti). |
| `data/content/story.json` | Dialog cerita antar-hari (Hari 2–30) beserta transmisi MANTIS. |
| `data/content/decisions.json` | Pilihan keputusan strategis antar-hari (Hari 2–30) beserta dampak credits, trust, dan modifier. |
| `data/content/daily_quests.json` | Daftar teks misi harian untuk Hari 1–30. |
| `data/content/challenges.json` | Daftar tantangan opsional harian beserta hadiah credits. |
| `data/content/quizzes.json` | Bank soal kuis cepat pasca-hari untuk Hari 1–30. |
| `data/content/terminal_missions.json` | Daftar misi terminal Linux interaktif untuk Hari 1–30. |
| `data/content/endings.json` | Variasi akhir cerita (ending) berdasarkan performa kampanye 30 hari. |
| `data/content/attack_cities.json` | Data 30 kota target Mode Attack (IP, topik, tingkat kesulitan, briefing, materi, tahap command, dan `FLAG{...}`). |

#### `Backend/Model/` — Entitas Domain Jaringan & Pertahanan
| File | Fungsi |
| :--- | :--- |
| `services.py` | Model layanan kota (`ServiceNode`, `CityNetwork`) untuk *Portal Warga*, *DB Kependudukan*, dan *Lampu Lalu Lintas* beserta perhitungan uptime. |
| `defenses.py` | Hierarki pertahanan (`Firewall`, `RateLimiter`, `IDS`, `AutoBlock`, `DefenseManager`) beserta biaya upgrade dan mitigasi kerusakan. |
| `events.py` | Model trafik & serangan (`ScanEvent`, `BruteEvent`, `DdosEvent`, `LegitEvent`, factory `make_event`). |
| `treasury.py` | `Treasury`: pengelolaan saldo *Security Credits* (tambah, belanja, validasi kecukupan saldo). |
| `__init__.py` | Inisialisasi paket `Backend.Model`. |

#### `Backend/Terminal/` — Simulasi Misi Terminal Linux
| File | Fungsi |
| :--- | :--- |
| `mission.py` | Dataclass `TerminalMission` dan `TerminalStep` untuk merepresentasikan langkah command Linux. |
| `session.py` | `TerminalSession`: menjalankan sesi terminal interaktif, batas maksimal 2x hint, dan perhitungan bonus credits (40 / 20 / 0). |
| `validators.py` | Normalisasi dan validasi command Linux yang diketik pemain (`normalize`, `build_validator`). |
| `__init__.py` | Ekspor modul terminal. |

---

### `Frontend/` — Antarmuka Pengguna (CustomTkinter)

| File | Fungsi |
| :--- | :--- |
| `main.py` | Entry point aplikasi: memuat `.env`, menghubungkan PostgreSQL auth, mengecek cache sesi login, dan mengatur alur antar `LoginWindow`, `ModeSelectWindow`, `GameController` (Defend), dan `AttackApp` (Attack). |
| `exceptions.py` | Hierarki exception khusus aplikasi (`NetwatchError`, `InvalidActionError`, `AuthError`, `UsernameTakenError`, `SaveFileError`, `ContentError`, dll.). |
| `README.md` | Catatan singkat terkait modul Frontend. |

#### `Frontend/Layout/` — Tema, Audio & Karakter
| File | Fungsi |
| :--- | :--- |
| `theme.py` | Palet warna gelap SOC, tipografi, tombol kustom `SmoothButton`, helper `maximize_window()`, dan `destroy_clean()`. |
| `sound.py` | `SoundManager`: pembangkit efek suara WAV prosedural & BGM ambient yang dijalankan secara asinkron di *background thread*. |
| `character.py` | Widget potret karakter vektor `CharacterAvatar` dan spanduk dialog `CharacterBanner` (*Sasha*, *Pak Darma*, *MANTIS*). |
| `__init__.py` | Inisialisasi paket `Frontend.Layout`. |

#### `Frontend/Page/` — Halaman Utama & Kontroler GUI
| File | Fungsi |
| :--- | :--- |
| `login_window.py` | `LoginWindow`: layar Masuk/Daftar dengan animasi jaringan `HeroCanvas`, pengukur kekuatan sandi, dan tombol Main sebagai Tamu. |
| `mode_select.py` | `ModeSelectWindow`: menu pemilihan **Mode Defend (30 Hari)** atau **Mode Attack (30 Kota CTF)** beserta ringkasan progres. |
| `app.py` | `NetwatchApp`: tata letak utama Mode Defend (HUD atas, peta isometrik, timeline, panel kanan, dan bar dialog bawah). |
| `controller.py` | `GameController`: penghubung antara `GameSession` (Backend) dan `NetwatchApp` (Frontend), mengatur loop tick, dialog, dan aksi pemain. |
| `attack_app.py` | `AttackApp`: dashboard Mode Attack berisi daftar 30 kota berfilter kesulitan, peta kota isometrik, checklist misi multi-tahap, *workbench* 5 tab (*Terminal, Web, File, Foto, Decoder*), dan kolom *Submit Flag*. |

#### `Frontend/Page/panels/` — Komponen Panel Dashboard
| File | Fungsi |
| :--- | :--- |
| `base.py` | Kelas dasar `Panel` dengan bingkai kartu konsisten dan kontrak `refresh()`. |
| `hud.py` | `HudPanel`: bar status atas (Bab/Hari, Security Credits, Uptime, Kepercayaan Publik, Security Score). |
| `map_canvas.py` | `MapCanvas`: peta kota isometrik 3D **Arunika Grid** (Mode Defend) yang responsif dengan animasi musuh dan laser pertahanan. |
| `attack_map.py` | `AttackMapCanvas`: peta kota isometrik 3D target (Mode Attack) dengan bar HP node yang berkurang saat diserang serta bendera kemenangan. |
| `missions.py` | `MissionPanel`: menampilkan misi harian, tantangan opsional, efek keputusan, dan peringatan adaptasi MANTIS. |
| `threat_feed.py` | `ThreatFeedPanel`: daftar alert trafik aktif beserta tombol **Selidiki** dan **Blokir**. |
| `shop.py` | `ShopPanel`: panel **Upgrade Pertahanan** (*Firewall*, *Rate Limiter*, *IDS*, *Auto-Block*). |
| `timeline.py` | `TimelineBar`: indikator garis waktu harian (0–30 detik) dan penanda gelombang serangan. |

#### `Frontend/Dialogs/` — Jendela Modal & Popup
| File | Fungsi |
| :--- | :--- |
| `base.py` | `ModalDialog`: kelas dasar dialog modal bergulir dengan helper heading, card, tombol, dan penutupan bersih. |
| `briefing.py` | `BriefingDialog`: tampilan materi harian, prolog, tantangan opsional, dan misi hari ini. |
| `story.py` | `StoryDialog`: dialog cerita antar-hari dan pemilihan keputusan strategis. |
| `terminal_dialog.py` | `TerminalDialog`: popup **Misi Terminal Linux** dengan spanduk karakter Sasha, efek suara, hint (maks 2x), dan layar *Review Materi*. |
| `debrief.py` | `DebriefDialog`: laporan akhir hari (bintang, statistik, grafik analitik, hasil misi, dan kuis cepat). |
| `recap.py` | `RecapChart`: grafik analitik uptime/kepercayaan publik dan garis waktu serangan di Debrief/Fail. |
| `result.py` | Kumpulan dialog hasil & navigasi: `FailDialog`, `EndingDialog`, `LevelMenuDialog` (30 hari), dan `HistoryDialog` (Riwayat Permainan). |

---

### `Test/` & `UML/`
| File / Folder | Fungsi |
| :--- | :--- |
| `Test/test_core.py` | Suite unit test otomatis (16 test) yang menguji konten 30 hari, validator terminal, simulasi kampanye, strategi AI MANTIS, autentikasi, serta seluruh 30 kota Mode Attack. |
| `UML/` | Diagram arsitektur OOP dalam format `.puml`, `.png`, dan `.svg` (`00-paket` hingga `07-gui`) yang mendokumentasikan struktur paket, domain model, pertahanan, engine, AI MANTIS, terminal, data/exception, dan GUI. |
