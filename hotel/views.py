import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .services import AuthService, OtelService, MisafirService, ResepsiyonService, YoneticiService, jwt_required

def login_page(request):
    return render(request, 'hotel/login.html')

def misafir_page(request):
    return render(request, 'hotel/misafir.html')

def resepsiyon_page(request):
    return render(request, 'hotel/resepsiyon.html')

def yonetici_page(request):
    return render(request, 'hotel/yonetici.html')

@csrf_exempt
def login_view(request):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    data = json.loads(request.body)
    kadi = data.get('kullanici_adi')
    sonuc = AuthService.login(kadi, data.get('sifre'))
    if not sonuc:
        return JsonResponse({'hata': 'Kullanici adi veya sifre hatali'}, status=401)
    detay = MisafirService.kullanici_detay(kadi)
    if detay:
        sonuc['misafir_id'] = detay['misafir_id']
        sonuc['personel_id'] = detay['personel_id']
    return JsonResponse(sonuc)

def oda_tipleri_view(request):
    tipler = MisafirService.oda_tipleri()
    return JsonResponse({'oda_tipleri': tipler})

def bos_odalar_view(request):
    giris = request.GET.get('giris')
    cikis = request.GET.get('cikis')
    oda_tipi = request.GET.get('oda_tipi_id') or None
    if not giris or not cikis:
        return JsonResponse({'hata': 'giris ve cikis tarihleri zorunludur'}, status=400)
    if giris >= cikis:
        return JsonResponse({'hata': 'Cikis tarihi giris tarihinden sonra olmalidir'}, status=400)
    odalar = OtelService.bos_odalari_ara(giris, cikis, oda_tipi)
    return JsonResponse({'bos_odalar': odalar})

@jwt_required(allowed_roles=['misafir', 'resepsiyon', 'yonetici'])
def misafir_rezervasyonlar_view(request):
    misafir_id = request.GET.get('misafir_id')
    if not misafir_id:
        return JsonResponse({'hata': 'misafir_id zorunludur'}, status=400)
    liste = MisafirService.rezervasyonlari_getir(misafir_id)
    return JsonResponse({'rezervasyonlar': liste})

@csrf_exempt
@jwt_required(allowed_roles=['misafir', 'resepsiyon', 'yonetici'])
def rezervasyon_olustur_view(request):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        if data.get('giris_tarihi', '') >= data.get('cikis_tarihi', ''):
            return JsonResponse({'hata': 'Cikis tarihi giris tarihinden sonra olmalidir'}, status=400)
        rez_id = OtelService.rezervasyon_yap(data)
        return JsonResponse({'mesaj': 'Rezervasyon olusturuldu', 'rezervasyon_id': rez_id}, status=201)
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@csrf_exempt
@jwt_required(allowed_roles=['misafir', 'resepsiyon', 'yonetici'])
def rezervasyon_iptal_view(request, rezervasyon_id):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        MisafirService.rezervasyon_iptal_et(rezervasyon_id, data['misafir_id'])
        return JsonResponse({'mesaj': 'Rezervasyon iptal edildi'})
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def aktif_konaklamalar_view(request):
    liste = ResepsiyonService.aktif_konaklamalari_getir()
    return JsonResponse({'aktif_konaklamalar': liste})

@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def ek_hizmetler_view(request):
    liste = ResepsiyonService.ek_hizmetleri_getir()
    return JsonResponse({'ek_hizmetler': liste})

@csrf_exempt
@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def konaklama_hizmet_ekle_view(request):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        kayit_id = ResepsiyonService.konaklamaya_hizmet_ekle(
            data['konaklama_id'], data['ek_hizmet_id'], data.get('adet', 1)
        )
        return JsonResponse({'mesaj': 'Ek hizmet eklendi', 'id': kayit_id}, status=201)
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@csrf_exempt
@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def oda_temizlendi_view(request, oda_id):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        ResepsiyonService.oda_temizle(oda_id, data.get('personel_id', 1))
        return JsonResponse({'mesaj': 'Oda bos durumuna alindi'})
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@csrf_exempt
@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def checkin_view(request):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        konaklama_id = OtelService.checkin_islemi(data['rezervasyon_id'], data.get('personel_id'))
        return JsonResponse({'mesaj': 'Check-in basarili', 'konaklama_id': konaklama_id})
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@csrf_exempt
@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def checkout_view(request):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        OtelService.checkout_islemi(data['konaklama_id'], data['tutar'], data.get('odeme_turu', 'Kredi Karti'))
        return JsonResponse({'mesaj': 'Check-out ve odeme islemi tamamlandi'})
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def konaklama_tutar_view(request, konaklama_id):
    hesap = OtelService.konaklama_hesabi_getir(konaklama_id)
    return JsonResponse({'hesap_detayi': hesap})

@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def gunluk_liste_view(request):
    liste = OtelService.gunluk_giris_cikislar()
    return JsonResponse({'bugun_giris_cikis': liste})

@jwt_required(allowed_roles=['resepsiyon', 'yonetici'])
def oda_durum_view(request):
    liste = OtelService.oda_ve_temizlik_durumlari()
    return JsonResponse({'oda_durumlari': liste})

@jwt_required(allowed_roles=['yonetici'])
def aylik_rapor_view(request):
    yil = int(request.GET.get('yil', 2026))
    ay = int(request.GET.get('ay', 10))
    rapor = OtelService.aylik_rapor(yil, ay)
    return JsonResponse({'rapor': rapor})

@jwt_required(allowed_roles=['yonetici'])
def sezon_fiyatlari_view(request):
    liste = YoneticiService.sezon_fiyatlarini_getir()
    return JsonResponse({'sezon_fiyatlari': liste})

@csrf_exempt
@jwt_required(allowed_roles=['yonetici'])
def sezon_fiyati_ekle_view(request):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        kayit_id = YoneticiService.sezon_fiyati_olustur(
            data['oda_tipi_id'], data['baslangic_tarihi'], data['bitis_tarihi'], data['gecelik_fiyat']
        )
        return JsonResponse({'mesaj': 'Sezon fiyati eklendi', 'id': kayit_id}, status=201)
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@csrf_exempt
@jwt_required(allowed_roles=['yonetici'])
def oda_ekle_view(request):
    if request.method != 'POST':
        return JsonResponse({'hata': 'Sadece POST desteklenir'}, status=405)
    try:
        data = json.loads(request.body)
        oda_id = YoneticiService.oda_olustur(data['oda_numarasi'], data['kat'], data['oda_tipi_id'])
        return JsonResponse({'mesaj': 'Oda eklendi', 'id': oda_id}, status=201)
    except Exception as e:
        return JsonResponse({'hata': str(e)}, status=400)

@jwt_required(allowed_roles=['yonetici'])
def islem_loglari_view(request):
    liste = YoneticiService.son_loglari_getir()
    return JsonResponse({'loglar': liste})
