from django.db import migrations

SQL_UPDATES = [
    """
    CREATE OR REPLACE VIEW vw_bugun_giris_cikis AS
    SELECT r.id AS rezervasyon_id, r.oda_id, m.ad, m.soyad, m.telefon, o.oda_numarasi,
           r.giris_tarihi, r.cikis_tarihi, r.kisi_sayisi, r.durum,
           CASE WHEN r.giris_tarihi = CURDATE() THEN 'Giris Yapacak'
                WHEN r.cikis_tarihi = CURDATE() THEN 'Cikis Yapacak' END AS islem_tipi
    FROM rezervasyon r
    INNER JOIN misafir m ON r.misafir_id = m.id
    INNER JOIN oda o ON r.oda_id = o.id
    WHERE (r.giris_tarihi = CURDATE() OR r.cikis_tarihi = CURDATE()) AND r.durum != 'iptal';
    """,
    "CREATE INDEX idx_rez_oda_tarih ON rezervasyon (oda_id, giris_tarihi, cikis_tarihi);",
    "CREATE INDEX idx_odeme_tarih ON odeme (tarih);"
]

class Migration(migrations.Migration):
    dependencies = [
        ('hotel', '0002_sql_objects'),
    ]
    operations = [
        migrations.RunSQL(SQL_UPDATES),
    ]
