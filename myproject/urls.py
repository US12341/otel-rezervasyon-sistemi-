from django.contrib import admin
from django.urls import path
from hotel import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.login_page),
    path('misafir/', views.misafir_page),
    path('resepsiyon/', views.resepsiyon_page),
    path('yonetici/', views.yonetici_page),
    path('api/login/', views.login_view),
    path('api/oda-tipleri/', views.oda_tipleri_view),
    path('api/odalar/bos/', views.bos_odalar_view),
    path('api/misafir/rezervasyonlar/', views.misafir_rezervasyonlar_view),
    path('api/rezervasyon/olustur/', views.rezervasyon_olustur_view),
    path('api/rezervasyon/<int:rezervasyon_id>/iptal/', views.rezervasyon_iptal_view),
    path('api/konaklama/aktif/', views.aktif_konaklamalar_view),
    path('api/ek-hizmetler/', views.ek_hizmetler_view),
    path('api/konaklama/hizmet-ekle/', views.konaklama_hizmet_ekle_view),
    path('api/oda/<int:oda_id>/temizlendi/', views.oda_temizlendi_view),
    path('api/konaklama/checkin/', views.checkin_view),
    path('api/konaklama/checkout/', views.checkout_view),
    path('api/konaklama/<int:konaklama_id>/tutar/', views.konaklama_tutar_view),
    path('api/rapor/gunluk-liste/', views.gunluk_liste_view),
    path('api/rapor/oda-durum/', views.oda_durum_view),
    path('api/rapor/aylik-gelir/', views.aylik_rapor_view),
    path('api/yonetici/sezon-fiyatlari/', views.sezon_fiyatlari_view),
    path('api/yonetici/sezon-fiyati-ekle/', views.sezon_fiyati_ekle_view),
    path('api/yonetici/oda-ekle/', views.oda_ekle_view),
    path('api/yonetici/loglar/', views.islem_loglari_view),
]
