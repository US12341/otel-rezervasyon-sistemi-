import jwt
import datetime
from functools import wraps
from django.conf import settings
from django.http import JsonResponse
from .models import Kullanici
from .repositories import OtelRepository

class AuthService:

    @staticmethod
    def login(kullanici_adi, sifre):
        kullanici = Kullanici.objects.filter(kullanici_adi=kullanici_adi, sifre=sifre).first()
        if not kullanici:
            return None

        payload = {
            'user_id': kullanici.id,
            'kullanici_adi': kullanici.kullanici_adi,
            'rol': kullanici.rol,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=12)
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        return {'token': token, 'rol': kullanici.rol, 'kullanici_adi': kullanici.kullanici_adi}

def jwt_required(allowed_roles=None):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return JsonResponse({'hata': 'Yetkisiz erisim: Token eksik'}, status=401)

            token = auth_header.split(' ')[1]
            try:
                payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
                request.user_payload = payload
                if allowed_roles and payload.get('rol') not in allowed_roles:
                    return JsonResponse({'hata': 'Bu islem icin yetkiniz yok'}, status=403)
            except jwt.ExpiredSignatureError:
                return JsonResponse({'hata': 'Token suresi dolmus'}, status=401)
            except jwt.InvalidTokenError:
                return JsonResponse({'hata': 'Gecersiz token'}, status=401)

            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

class OtelService:

    @staticmethod
    def bos_odalari_ara(giris, cikis, oda_tipi_id=None):
        return OtelRepository.bos_odalari_getir(giris, cikis, oda_tipi_id)

    @staticmethod
    def rezervasyon_yap(data):
        return OtelRepository.rezervasyon_olustur(
            data['misafir_id'], data['oda_id'], data['giris_tarihi'], data['cikis_tarihi'], data['kisi_sayisi']
        )

    @staticmethod
    def checkin_islemi(rezervasyon_id, personel_id):
        return OtelRepository.checkin_yap(rezervasyon_id, personel_id)

    @staticmethod
    def checkout_islemi(konaklama_id, odeme_tutari, odeme_turu):
        return OtelRepository.checkout_transaction(konaklama_id, odeme_tutari, odeme_turu)

    @staticmethod
    def konaklama_hesabi_getir(konaklama_id):
        return OtelRepository.konaklama_tutar_hesapla(konaklama_id)

    @staticmethod
    def aylik_rapor(yil, ay):
        return OtelRepository.aylik_rapor_getir(yil, ay)

    @staticmethod
    def gunluk_giris_cikislar():
        return OtelRepository.bugun_giris_cikis_listesi()

    @staticmethod
    def oda_ve_temizlik_durumlari():
        return OtelRepository.oda_durum_temizlik_listesi()

from .repositories import MisafirRepository

class MisafirService:
    @staticmethod
    def kullanici_detay(kullanici_adi):
        return MisafirRepository.kullanici_detay_getir(kullanici_adi)

    @staticmethod
    def oda_tipleri():
        return MisafirRepository.oda_tipleri_getir()

    @staticmethod
    def rezervasyonlari_getir(misafir_id):
        return MisafirRepository.misafir_rezervasyonlari(misafir_id)

    @staticmethod
    def rezervasyon_iptal_et(rezervasyon_id, misafir_id):
        etkilenen = MisafirRepository.rezervasyon_iptal(rezervasyon_id, misafir_id)
        if etkilenen == 0:
            raise ValueError('Rezervasyon iptal edilemedi')
        return True

from .repositories import ResepsiyonRepository

class ResepsiyonService:
    @staticmethod
    def aktif_konaklamalari_getir():
        return ResepsiyonRepository.aktif_konaklamalar()

    @staticmethod
    def ek_hizmetleri_getir():
        return ResepsiyonRepository.ek_hizmetler_getir()

    @staticmethod
    def konaklamaya_hizmet_ekle(konaklama_id, ek_hizmet_id, adet):
        if int(adet) <= 0:
            raise ValueError('Adet 0 dan buyuk olmali')
        return ResepsiyonRepository.hizmet_ekle(konaklama_id, ek_hizmet_id, int(adet))

    @staticmethod
    def oda_temizle(oda_id, personel_id):
        return ResepsiyonRepository.oda_temizlendi(oda_id, personel_id)

from .repositories import YoneticiRepository

class YoneticiService:
    @staticmethod
    def sezon_fiyatlarini_getir():
        return YoneticiRepository.sezon_fiyatlari_getir()

    @staticmethod
    def sezon_fiyati_olustur(oda_tipi_id, baslangic, bitis, fiyat):
        if float(fiyat) <= 0:
            raise ValueError('Gecelik fiyat 0 dan buyuk olmali')
        if baslangic >= bitis:
            raise ValueError('Bitis tarihi baslangictan buyuk olmali')
        return YoneticiRepository.sezon_fiyati_ekle(oda_tipi_id, baslangic, bitis, float(fiyat))

    @staticmethod
    def oda_olustur(oda_numarasi, kat, oda_tipi_id):
        if not oda_numarasi or int(kat) <= 0:
            raise ValueError('Gecersiz oda bilgisi')
        return YoneticiRepository.yeni_oda_ekle(oda_numarasi.strip(), int(kat), int(oda_tipi_id))

    @staticmethod
    def son_loglari_getir():
        return YoneticiRepository.islem_loglari_getir(50)
