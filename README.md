# 📚 Akıllı Kütüphane Sistemi

Flask ile yazılmış, **katmanlı mimariye** sahip bir kütüphane yönetim uygulaması. Üyeler kitap arayıp ödünç alır ve
iade eder, gecikmede ceza otomatik hesaplanır, yönetici paneli istatistikleri grafiklerle gösterir. Yerel bir LLM
(Ollama + DeepSeek-R1) ile çalışan **AI asistan**, kütüphanedeki gerçek kitaplara bakarak öneri yapar.

![Katalog](docs/screenshots/katalog.png)

![Yönetici paneli](docs/screenshots/admin-paneli.png)

## Özellikler

**Üye**
- Kayıt, giriş, e-posta ile şifre sıfırlama (süreli token)
- Kitap kataloğu: sayfalama, isim / yazar / barkod ile canlı arama
- Ödünç alma ve iade; aynı anda en fazla 5 kitap, 15 günlük süre (ayarlanabilir)
- Gecikme cezası otomatik hesaplanır, cezalar hesaptaki bakiyeden ödenir
- Profilde aktif ödünçler, yaklaşan ve geciken iade bildirimleri

**Yönetici**
- Kitap, yazar ve kategori ekleme / düzenleme / silme; kapak resmi yükleme (otomatik boyutlandırma)
- Yeni üyeleri onaylama (onaysız üye kitap alamaz), bakiye güncelleme, ceza affetme
- İstatistik paneli: toplam / müsait / ödünçteki kitap, kategori dağılımı (Chart.js), son 30 gün

**AI asistan (Ollama)**
- Sohbet, kişiye özel kitap önerisi, kitap ve yazar hakkında bilgi
- Sadece kütüphanede gerçekten olan kitapları önermesi için güncel katalog prompt'a eklenir
- Ollama kapalıysa arayüz bunu gösterir, uygulamanın geri kalanı etkilenmez

**Güvenlik**
- Bcrypt ile şifre hash'leme, tüm formlarda CSRF koruması (Flask-WTF)
- Girişte brute-force koruması: IP + kullanıcı adı başına 5 dakikada 5 deneme
- IDOR koruması (kullanıcı başkasının kitabını iade edemez), admin endpoint'lerinde yetki kontrolü
- Dosya yüklemede uzantı kontrolü ve rastgele dosya adı
- Gizli bilgiler `.env` dosyasından okunur

## Mimari

İstek, her katmanın tek bir işi olduğu bir zincirden geçer:

```
Tarayıcı ──► Controller ──► Service ──► Repository ──► Model ──► Veritabanı
             (Blueprint)    (iş kuralı)  (sorgular)     (SQLAlchemy)
```

| Katman | Klasör | Görevi |
|---|---|---|
| Controller | `library/controllers/` | HTTP isteğini karşılar, formu doğrular, servisi çağırır, şablonu döndürür. 6 blueprint: `main`, `auth`, `book`, `admin`, `api`, `ai` |
| Service | `library/services/` | İş kuralları. Ör. `loan_service`: "üye onaylı mı, limiti dolmuş mu, kitap müsait mi?" kontrolleri ve ceza hesabı |
| Repository | `library/repositories/` | Veritabanına giden tüm sorgular. Servisler veritabanına doğrudan dokunmaz |
| Model | `library/models/` | Tabloların Python karşılıkları: `User`, `Book`, `Author`, `Category`, `Borrow` |
| Middleware | `library/middleware/` | İstek controller'a ulaşmadan çalışan kodlar (rate limiter) |

Veritabanı şeması **Flask-Migrate (Alembic)** ile sürümlenir (`migrations/`).

## Teknolojiler

Python · Flask · Flask-SQLAlchemy · Flask-Migrate · Flask-Login · Flask-WTF · Flask-Bcrypt · Flask-Mail ·
MySQL / SQLite · Pillow · Ollama (DeepSeek-R1 8B) · Bootstrap 4 · Chart.js

## Kurulum

```bash
git clone https://github.com/HimmetDemir45/SmartLibrarySystem.git
cd SmartLibrarySystem

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS
pip install -r requirements.txt

copy .env.example .env          # Linux / macOS: cp .env.example .env
```

`.env` içinde en az `SECRET_KEY` ve `DATABASE_URI` değerlerini doldurun. MySQL kullanacaksanız
`pip install pymysql` ile sürücüyü de kurun. Sonra örnek verileri yükleyip uygulamayı başlatın:

```bash
python seed.py      # tabloları sıfırdan oluşturur ve örnek veri ekler (mevcut veriyi SİLER)
python run.py       # http://127.0.0.1:5000
```

`seed.py` sonrası giriş bilgileri:

| Rol | Kullanıcı | Şifre |
|---|---|---|
| Admin | `admin` | `admin123` |
| Üye (onaylı, 100 TL bakiye) | `batu` | `123` |
| Üye (yönetici onayı bekliyor) | `ahmet` | `123456` |

Var olan bir kullanıcıyı admin yapmak için: `python make_admin.py <kullanici_adi>`

**AI asistan için (opsiyonel):** [Ollama](https://ollama.com) kurun, `ollama pull deepseek-r1:8b` çalıştırın.
Farklı bir model veya adres için `.env` içindeki `OLLAMA_MODEL` / `OLLAMA_BASE_URL` değerlerini değiştirin.

### Demo modu

Ceza sistemini sunumda 15 gün beklemeden göstermek için `.env` içinde `DEMO_MODE=1` yapın.
Bu modda ödünç süresi ve ceza birimi **gün yerine dakika** olur (15 dakikalık ödünç, geciken her dakika için ceza).

## Ortam değişkenleri

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `SECRET_KEY` | — (zorunlu) | Flask oturum anahtarı |
| `DATABASE_URI` | — (zorunlu) | SQLAlchemy bağlantı adresi |
| `DAILY_FINE` | `50` | Gecikilen her gün için ceza (TL) |
| `MAX_BOOKS_PER_USER` | `5` | Aynı anda ödünç alınabilecek kitap |
| `LOAN_PERIOD_DAYS` | `15` | Ödünç süresi |
| `DEMO_MODE` | `0` | `1` ise süre ve ceza birimi dakika olur |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama sunucusu |
| `OLLAMA_MODEL` | `deepseek-r1:8b` | AI asistan modeli |
| `EMAIL_USER`, `EMAIL_PASS` | — | Şifre sıfırlama e-postası için Gmail hesabı |

## Proje yapısı

```
SmartLibrarySystem/
├── config.py               # .env'den ayarları okur
├── run.py                  # uygulamayı başlatır
├── seed.py                 # örnek veri
├── make_admin.py           # kullanıcıyı admin yapar
├── security_tests.py       # çalışan sunucuya karşı güvenlik testleri
├── library/
│   ├── controllers/        # blueprint'ler
│   ├── services/           # iş mantığı (ödünç, ceza, AI, rapor, istatistik, bildirim)
│   ├── repositories/       # veritabanı sorguları
│   ├── models/             # SQLAlchemy modelleri
│   ├── middleware/         # rate limiter
│   ├── templates/          # Jinja2 şablonları
│   └── static/             # CSS, JS, kitap kapakları
├── migrations/             # Alembic migration'ları
└── docs/                   # migration rehberi, güvenlik test raporu, ekran görüntüleri
```

## Bilinen sınırlamalar

- Rate limiter bellekte tutulur. Sunucu yeniden başlayınca sıfırlanır ve birden fazla worker arasında paylaşılmaz
  (üretimde Redis gibi bir depo gerekir).
- `security_tests.py` formlara CSRF token göndermediği için güncel sürümde girişler reddediliyor ve testlerin
  çoğu bu yüzden başarısız görünüyor. Testlerin CSRF token'ı formdan okuyacak şekilde güncellenmesi gerekiyor.

## Dokümanlar

- [Migration rehberi](docs/MIGRATION_REHBERI.md)
- [Güvenlik test raporu](docs/SECURITY_TEST_REPORT.md)
