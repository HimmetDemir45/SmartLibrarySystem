"""Bir kullanıcıyı admin yapar. Kullanım: python make_admin.py <kullanici_adi>"""
import sys

from library import app, db
from library.models import User

if len(sys.argv) != 2:
    print("Kullanım: python make_admin.py <kullanici_adi>")
    sys.exit(1)

with app.app_context():
    username_to_make_admin = sys.argv[1]

    user = User.query.filter_by(username=username_to_make_admin).first()

    if user:
        user.is_admin = True
        db.session.commit()
        print(f"BAŞARILI: {user.username} artık bir Admin!")
    else:
        print("HATA: Kullanıcı bulunamadı. İsmi doğru yazdığına emin ol.")