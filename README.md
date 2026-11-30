# Akıllı Kütüphane Sistemi

Flask ile yazdığım kütüphane yönetim uygulaması. Kullanıcılar kitap ödünç alıp iade edebiliyor, geç iadede ceza
hesaplanıyor. Admin paneli ve Ollama ile çalışan bir AI asistan da var.

![Katalog](docs/screenshots/katalog.png)
![Admin paneli](docs/screenshots/admin-paneli.png)

## Özellikler

- Kayıt, giriş, e-posta ile şifre sıfırlama
- Kitap arama (isim, yazar, barkod)
- Ödünç alma / iade, gecikme cezası, cezayı bakiyeden ödeme
- Admin paneli: kitap, yazar, kategori yönetimi, kullanıcı onaylama, istatistikler
- AI asistan: kitap önerisi, kitap ve yazar hakkında bilgi (Ollama + deepseek-r1:8b)
- CSRF koruması, girişte deneme sınırı, bcrypt ile şifreleme

## Kurulum

```bash
pip install -r requirements.txt
copy .env.example .env
```

`.env` içinde `SECRET_KEY` ve `DATABASE_URI` değerlerini doldur (MySQL için `pip install pymysql` da gerekli).

```bash
python seed.py   # veritabanını sıfırlar ve örnek veri ekler
python run.py    # http://127.0.0.1:5000
```

Örnek kullanıcılar: `admin / admin123`, `batu / 123`

Bir kullanıcıyı admin yapmak için: `python make_admin.py <kullanici_adi>`

AI asistan için Ollama kurulu olmalı: `ollama pull deepseek-r1:8b`

## Demo modu

`.env` içinde `DEMO_MODE=1` yapılırsa ödünç süresi ve ceza gün yerine dakika üzerinden hesaplanır.
Ceza sistemini hızlıca denemek için.

## Proje yapısı

```
library/
  controllers/    istekleri karşılayan kısım
  services/       iş mantığı (ödünç, ceza, AI ...)
  repositories/   veritabanı sorguları
  models/         veritabanı tabloları
  templates/      HTML sayfaları
migrations/       veritabanı migration'ları
```

## Notlar

- `security_tests.py` şu an formlara CSRF token göndermediği için çoğu test giriş yapamıyor, güncellenmesi gerekiyor.
- Migration ile ilgili notlar: [docs/MIGRATION_REHBERI.md](docs/MIGRATION_REHBERI.md)
