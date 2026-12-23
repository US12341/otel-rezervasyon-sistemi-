# Otel Rezervasyon ve Konaklama Yonetim Sistemi - Proje Raporu

**Ders:** YZM2033 Veri Tabani Yonetim Sistemleri  
**Ogrenci:** Usame Hamada  
**Teknolojiler:** Python, Django, MySQL (InnoDB), PyJWT, Bootstrap 5

## 1. Proje Ozeti ve Mimari

Bu proje bir otelin oda, misafir, rezervasyon, konaklama (check-in / check-out), ek hizmet, odeme ve temizlik sureclerini yonetmek icin gelistirilmistir. Backend tarafinda katmanli yapi kullanilmistir:

- **Models (`hotel/models.py`):** 13 adet iliskisel tablo tanimi.
- **Repository (`hotel/repositories.py`):** Ham SQL sorgulari, stored procedure cagrilari (`callproc`), view okumalari ve `START TRANSACTION / COMMIT / ROLLBACK` islemleri.
- **Service (`hotel/services.py`):** Is kurallari, JWT uretimi (`HS256`) ve rol bazli erisim kontrolu (`jwt_required`).
- **Views (`hotel/views.py`):** REST API endpointleri ve HTML sayfalarin sunumu.
- **Database (`database/`):** Tablo DDL scripti (`tablolar.sql`) ve trigger, stored procedure, view ve indeks scripti (`schema_objects.sql`).

## 2. Veritabani Semasi ve ER Diyagrami (13 Tablo)

Sistemde toplam 13 ana tablo bulunmaktadir: `oda_tipi`, `oda`, `sezon_fiyati`, `misafir`, `personel`, `kullanici`, `rezervasyon`, `konaklama`, `ek_hizmet`, `konaklama_hizmeti`, `odeme`, `temizlik_kaydi` ve `islem_log`.

```mermaid
erDiagram
    oda_tipi ||--o{ oda : icerir
    oda_tipi ||--o{ sezon_fiyati : fiyatlandirir
    oda ||--o{ rezervasyon : rezerve_edilir
    oda ||--o{ temizlik_kaydi : temizlenir
    misafir ||--o{ rezervasyon : olusturur
    misafir ||--o| kullanici : hesaba_sahiptir
    personel ||--o| kullanici : hesaba_sahiptir
    personel ||--o{ konaklama : islem_yapar
    personel ||--o{ temizlik_kaydi : uygular
    rezervasyon ||--o| konaklama : donusur
    konaklama ||--o{ konaklama_hizmeti : alir
    ek_hizmet ||--o{ konaklama_hizmeti : kullanilir
    konaklama ||--o{ odeme : odenir
    islem_log {
        bigint id PK
        varchar tablo_adi
        varchar islem_turu
        bigint kayit_id
        text aciklama
        datetime tarih
    }
```

## 3. Normalizasyon (3NF)

Tablolar 3. Normal Form kurallarina gore ayristirilmistir:

- **1NF:** Her sutunda atomik degerler tutulur. Tekrarlayan gruplar (ornegin bir konaklamadaki birden fazla ek hizmet veya bir odanin gecmis temizlik kayitlari) ayri tablolara alinmistir (`konaklama_hizmeti`, `temizlik_kaydi`).
- **2NF:** Tum tablolar tekil `id` birincil anahtarina sahiptir; kismi bagimlilik bulunmaz. Ara tablo olan `konaklama_hizmeti` icinde sadece o kayda ait `adet` bilgisi tutulur, hizmetin birim fiyati `ek_hizmet` tablosundadir.
- **3NF:** Gecisli bagimliliklar engellenmistir. Oda tipi ozellikleri (`tip_adi`, `kapasite`, `temel_fiyat`) her odada tekrarlanmak yerine `oda_tipi` tablosunda tutulur. Donemsel fiyatlar `sezon_fiyati` tablosuna, giris kimlik bilgileri ise `misafir` ve `personel` tablolarindan ayrilarak `kullanici` tablosuna tasinmistir.

## 4. Veritabani Nesneleri

### Triggerlar (4 Adet)
1. **`trg_rezervasyon_cakisma_engelle` (`BEFORE INSERT ON rezervasyon`):** Iptal edilmemis mevcut rezervasyonlarla tarih cakismasi varsa (`NEW.giris_tarihi < cikis_tarihi AND NEW.cikis_tarihi > giris_tarihi`) `SQLSTATE '45000'` ile eklemeyi engeller.
2. **`trg_konaklama_durum_guncelle` (`AFTER UPDATE ON konaklama`):** `gercek_giris_zamani` doldugunda oda durumunu `dolu`, `gercek_cikis_zamani` doldugunda `temizlikte` yapar.
3. **`trg_rezervasyon_log` (`AFTER INSERT ON rezervasyon`):** Yeni rezervasyon kaydini `islem_log` tablosuna yazar.
4. **`trg_odeme_log` (`AFTER INSERT ON odeme`):** Alinan odemeyi `islem_log` tablosuna yazar.

### Stored Procedureler (3 Adet)
1. **`sp_bos_odalari_getir(giris, cikis, oda_tipi_id)`:** Verilen tarih araliginda cakisan aktif rezervasyonu olmayan bos odalari listeler.
2. **`sp_konaklama_toplam_tutar(konaklama_id)`:** Sezon fiyati varsa sezon fiyatini, yoksa temel oda fiyatini kullanarak gece sayisi uzerinden oda tutarini hesaplar ve ek hizmet tutarini ekleyerek toplam hesabi dondurur.
3. **`sp_aylik_doluluk_ve_gelir(yil, ay)`:** Secilen ay icin toplam rezervasyon sayisini, doluluk oranini ve toplam odeme gelirini hesaplar.

### Viewlar (2 Adet)
1. **`vw_bugun_giris_cikis`:** `CURDATE()` degerine gore bugun giris veya cikis yapacak aktif rezervasyonlari misafir ve oda bilgileriyle birlikte getirir.
2. **`vw_oda_durum_temizlik`:** Odalarin guncel durumunu (`bos`, `dolu`, `temizlikte`) ve en son temizlik tarihini birlestirir.

## 5. Transaction Yonetimi ve ROLLBACK

Check-out sureci `hotel/repositories.py` icindeki `checkout_transaction` fonksiyonunda InnoDB transaction blogu icinde yurutulur:

1. `START TRANSACTION` baslatilir.
2. `konaklama` tablosunda `gercek_cikis_zamani = NOW()` guncellenir (bu adimda trigger oda durumunu `temizlikte` olarak gunceller).
3. Odeme tutari kontrol edilir (`<= 0` ise hata firlatilir).
4. `odeme` tablosuna kayit eklenir ve `rezervasyon` durumu `tamamlandi` yapilir.
5. Tum adimlar basariliysa `COMMIT`, herhangi bir hata olusursa `ROLLBACK` calistirilir ve hem `konaklama` guncellemesi hem de triggerin degistirdigi oda durumu geri alinir.

## 6. Indeksleme ve EXPLAIN Performans Analizi

Sik calisan tarih ve oda filtrelemeleri icin iki performans indeksi tanimlanmistir:
- `idx_rez_oda_tarih` -> `rezervasyon (oda_id, giris_tarihi, cikis_tarihi)`
- `idx_odeme_tarih` -> `odeme (tarih)`

Ornek veri (208 rezervasyon, 185 odeme) uzerinde MySQL `EXPLAIN` ciktilari:

| Sorgu | Kullanilan Indeks | Access Type | Taranan Satir (Indeksli) | Toplam Tablo Satiri (Full Scan) | Extra |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SELECT * FROM rezervasyon WHERE oda_id = 1 AND giris_tarihi < '2026-12-30' AND cikis_tarihi > '2026-12-25'` | `idx_rez_oda_tarih` | `ref` | 13 | 208 | `Using index condition` |
| `SELECT SUM(tutar) FROM odeme WHERE tarih BETWEEN '2026-12-17 00:00:00' AND '2026-12-18 23:59:59'` | `idx_odeme_tarih` | `range` | 5 | 185 | `Using index condition` |

Indeksler sayesinde rezervasyon cakisma/uygunluk aramalarinda taranan satir sayisi 208'den 13'e, belirli tarih araligi odeme sorgularinda 185'ten 5'e dusmustur. Genis tarih araliklarinda (tablonun buyuk kismini kapsayan sorgularda) MySQL optimizer maliyet hesabina gore `ALL` taramasini secmektedir.

## 7. Yetkilendirme (JWT) ve Roller

`POST /api/login/` endpointi kullaniciyi dogruladiktan sonra `HS256` algoritmasi ile 12 saat gecerli JWT uretir. `jwt_required(allowed_roles=[...])` decoratoru her istekte `Authorization: Bearer <token>` basligini cozer:
- Token yoksa veya suresi dolmussa `401 Unauthorized` doner.
- Kullanicinin rolu endpointin izin verdigi rollerde degilse `403 Forbidden` doner.

Roller:
- **misafir:** Bos oda arama, rezervasyon olusturma, kendi rezervasyonlarini gorme ve iptal etme.
- **resepsiyon:** Gunluk giris/cikis listesi, check-in, ek hizmet ekleme, fatura hesaplama, check-out ve oda temizlik durumu guncelleme.
- **yonetici:** Aylik doluluk/gelir raporu, sezon fiyati ekleme, yeni oda ekleme, sistem islem loglari ve resepsiyon ekranina erisim.
