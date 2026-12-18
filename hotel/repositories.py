from django.db import connection

def dictfetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

class OtelRepository:

    @staticmethod
    def bos_odalari_getir(giris_tarihi, cikis_tarihi, oda_tipi_id=None):
        with connection.cursor() as cursor:
            cursor.callproc('sp_bos_odalari_getir', [giris_tarihi, cikis_tarihi, oda_tipi_id])
            return dictfetchall(cursor)

    @staticmethod
    def konaklama_tutar_hesapla(konaklama_id):
        with connection.cursor() as cursor:
            cursor.callproc('sp_konaklama_toplam_tutar', [konaklama_id])
            sonuc = dictfetchall(cursor)
            return sonuc[0] if sonuc else None

    @staticmethod
    def aylik_rapor_getir(yil, ay):
        with connection.cursor() as cursor:
            cursor.callproc('sp_aylik_doluluk_ve_gelir', [yil, ay])
            sonuc = dictfetchall(cursor)
            return sonuc[0] if sonuc else None

    @staticmethod
    def bugun_giris_cikis_listesi():
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM vw_bugun_giris_cikis")
            return dictfetchall(cursor)

    @staticmethod
    def oda_durum_temizlik_listesi():
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM vw_oda_durum_temizlik")
            return dictfetchall(cursor)

    @staticmethod
    def rezervasyon_olustur(misafir_id, oda_id, giris_tarihi, cikis_tarihi, kisi_sayisi):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO rezervasyon (misafir_id, oda_id, giris_tarihi, cikis_tarihi, kisi_sayisi, durum, olusturma_tarihi)
                VALUES (%s, %s, %s, %s, %s, 'onaylandi', NOW())
                """,
                [misafir_id, oda_id, giris_tarihi, cikis_tarihi, kisi_sayisi]
            )
            return cursor.lastrowid

    @staticmethod
    def checkin_yap(rezervasyon_id, personel_id):
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO konaklama (rezervasyon_id, personel_id, gercek_giris_zamani) VALUES (%s, %s, NOW())",
                [rezervasyon_id, personel_id]
            )
            konaklama_id = cursor.lastrowid
            cursor.execute("UPDATE konaklama SET gercek_giris_zamani = NOW() WHERE id = %s", [konaklama_id])
            return konaklama_id

    @staticmethod
    def checkout_transaction(konaklama_id, odeme_tutari, odeme_turu):
        with connection.cursor() as cursor:
            try:
                cursor.execute("START TRANSACTION;")

                cursor.execute(
                    "UPDATE konaklama SET gercek_cikis_zamani = NOW() WHERE id = %s AND gercek_cikis_zamani IS NULL",
                    [konaklama_id]
                )
                if cursor.rowcount == 0:
                    raise Exception("Aktif konaklama bulunamadi veya zaten cikis yapilmis.")

                if float(odeme_tutari) <= 0:
                    raise Exception("Gecersiz odeme tutari! Islem geri alindi (ROLLBACK).")

                cursor.execute(
                    "INSERT INTO odeme (konaklama_id, tutar, odeme_turu, tarih) VALUES (%s, %s, %s, NOW())",
                    [konaklama_id, odeme_tutari, odeme_turu]
                )

                cursor.execute(
                    "UPDATE rezervasyon SET durum = 'tamamlandi' WHERE id = (SELECT rezervasyon_id FROM konaklama WHERE id = %s)",
                    [konaklama_id]
                )

                cursor.execute("COMMIT;")
                return True
            except Exception as e:
                cursor.execute("ROLLBACK;")
                raise e

class MisafirRepository:
    @staticmethod
    def kullanici_detay_getir(kullanici_adi):
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT misafir_id, personel_id FROM kullanici WHERE kullanici_adi = %s",
                [kullanici_adi]
            )
            row = cursor.fetchone()
            if not row:
                return None
            return {'misafir_id': row[0], 'personel_id': row[1]}

    @staticmethod
    def oda_tipleri_getir():
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, tip_adi, kapasite, temel_fiyat FROM oda_tipi ORDER BY id")
            cols = [c[0] for c in cursor.description]
            return [dict(zip(cols, r)) for r in cursor.fetchall()]

    @staticmethod
    def misafir_rezervasyonlari(misafir_id):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT r.id, o.oda_numarasi, ot.tip_adi, r.giris_tarihi, r.cikis_tarihi, r.kisi_sayisi, r.durum
                FROM rezervasyon r
                INNER JOIN oda o ON r.oda_id = o.id
                INNER JOIN oda_tipi ot ON o.oda_tipi_id = ot.id
                WHERE r.misafir_id = %s
                ORDER BY r.giris_tarihi DESC
                """,
                [misafir_id]
            )
            cols = [c[0] for c in cursor.description]
            sonuclar = []
            for r in cursor.fetchall():
                satir = dict(zip(cols, r))
                satir['giris_tarihi'] = str(satir['giris_tarihi'])
                satir['cikis_tarihi'] = str(satir['cikis_tarihi'])
                sonuclar.append(satir)
            return sonuclar

    @staticmethod
    def rezervasyon_iptal(rezervasyon_id, misafir_id):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE rezervasyon
                SET durum = 'iptal'
                WHERE id = %s AND misafir_id = %s AND durum NOT IN ('tamamlandi', 'iptal')
                """,
                [rezervasyon_id, misafir_id]
            )
            return cursor.rowcount

from .models import KonaklamaHizmeti, TemizlikKaydi

class ResepsiyonRepository:
    @staticmethod
    def aktif_konaklamalar():
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT k.id AS konaklama_id, k.rezervasyon_id, o.oda_numarasi, m.ad, m.soyad, k.gercek_giris_zamani
                FROM konaklama k
                INNER JOIN rezervasyon r ON k.rezervasyon_id = r.id
                INNER JOIN oda o ON r.oda_id = o.id
                INNER JOIN misafir m ON r.misafir_id = m.id
                WHERE k.gercek_cikis_zamani IS NULL
                ORDER BY k.gercek_giris_zamani DESC
                """
            )
            cols = [c[0] for c in cursor.description]
            sonuclar = []
            for r in cursor.fetchall():
                satir = dict(zip(cols, r))
                satir['gercek_giris_zamani'] = str(satir['gercek_giris_zamani'])
                sonuclar.append(satir)
            return sonuclar

    @staticmethod
    def ek_hizmetler_getir():
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, hizmet_adi, birim_fiyat FROM ek_hizmet ORDER BY id")
            cols = [c[0] for c in cursor.description]
            sonuclar = []
            for r in cursor.fetchall():
                satir = dict(zip(cols, r))
                satir['birim_fiyat'] = float(satir['birim_fiyat'])
                sonuclar.append(satir)
            return sonuclar

    @staticmethod
    def hizmet_ekle(konaklama_id, ek_hizmet_id, adet):
        kayit = KonaklamaHizmeti.objects.create(
            konaklama_id=konaklama_id,
            ek_hizmet_id=ek_hizmet_id,
            adet=adet
        )
        return kayit.id

    @staticmethod
    def oda_temizlendi(oda_id, personel_id):
        with connection.cursor() as cursor:
            cursor.execute("UPDATE oda SET durum = 'bos' WHERE id = %s", [oda_id])
        TemizlikKaydi.objects.create(
            oda_id=oda_id,
            personel_id=personel_id,
            durum='Tamamlandi'
        )
        return True

from .models import SezonFiyati, Oda

class YoneticiRepository:
    @staticmethod
    def sezon_fiyatlari_getir():
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT sf.id, ot.tip_adi, sf.baslangic_tarihi, sf.bitis_tarihi, sf.gecelik_fiyat
                FROM sezon_fiyati sf
                INNER JOIN oda_tipi ot ON sf.oda_tipi_id = ot.id
                ORDER BY sf.baslangic_tarihi DESC
                """
            )
            cols = [c[0] for c in cursor.description]
            sonuclar = []
            for r in cursor.fetchall():
                satir = dict(zip(cols, r))
                satir['baslangic_tarihi'] = str(satir['baslangic_tarihi'])
                satir['bitis_tarihi'] = str(satir['bitis_tarihi'])
                satir['gecelik_fiyat'] = float(satir['gecelik_fiyat'])
                sonuclar.append(satir)
            return sonuclar

    @staticmethod
    def sezon_fiyati_ekle(oda_tipi_id, baslangic, bitis, fiyat):
        kayit = SezonFiyati.objects.create(
            oda_tipi_id=oda_tipi_id,
            baslangic_tarihi=baslangic,
            bitis_tarihi=bitis,
            gecelik_fiyat=fiyat
        )
        return kayit.id

    @staticmethod
    def yeni_oda_ekle(oda_numarasi, kat, oda_tipi_id):
        oda = Oda.objects.create(
            oda_numarasi=oda_numarasi,
            kat=kat,
            oda_tipi_id=oda_tipi_id,
            durum='bos'
        )
        return oda.id

    @staticmethod
    def islem_loglari_getir(limit=50):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, tablo_adi, islem_turu, kayit_id, aciklama, tarih
                FROM islem_log
                ORDER BY id DESC
                LIMIT %s
                """,
                [limit]
            )
            cols = [c[0] for c in cursor.description]
            sonuclar = []
            for r in cursor.fetchall():
                satir = dict(zip(cols, r))
                satir['tarih'] = str(satir['tarih'])
                sonuclar.append(satir)
            return sonuclar
