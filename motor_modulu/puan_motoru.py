# puan_motoru.py - Yüksek Hızlı Vektörel Motor
import pandas as pd
import config

def puanlari_hesapla(df):
    if df is None or df.empty:
        return {i: 0 for i in range(1, 91)}

    puanlar = {i: 0 for i in range(1, 91)}
    
    sayi_sutunlari = [col for col in df.columns if 'say' in str(col).lower()][:6]
    if len(sayi_sutunlari) < 6:
        sayi_sutunlari = list(df.columns[1:7])
        
    son_15_donem = df.head(15)
    son_10_donem = df.head(10)
    son_5_donem  = df.head(5)

    toplam_cekilis = len(df)
    genel_frekans = {i: 0 for i in range(1, 91)}
    
    for col in sayi_sutunlari:
        counts = df[col].value_counts()
        for num, count in counts.items():
            if 1 <= num <= 90:
                genel_frekans[num] += count

    # =====================================================================
    # 🚀 YENİ TURBO KURAKLIK MOTORU (KASMAYI KÖKÜNDEN ÇÖZEN SİSTEM)
    # Satır satır okumayı bıraktık. Tüm veriyi bir matrise alıp saniyesinde tarıyoruz.
    # =====================================================================
    matris = df[sayi_sutunlari].values
    kuraklik_haftasi = {i: toplam_cekilis for i in range(1, 91)}
    
    for satir_indeksi, satir_sayilari in enumerate(matris):
        for sayi in satir_sayilari:
            # Sayıyı ilk gördüğümüz satır, onun kuraklık haftasıdır.
            if 1 <= sayi <= 90 and kuraklik_haftasi[sayi] == toplam_cekilis:
                kuraklik_haftasi[sayi] = satir_indeksi

    # =====================================================================
    # ANA PUANLAMA DÖNGÜSÜ
    # =====================================================================
    for i in range(1, 91):
        oran = (genel_frekans[i] / (toplam_cekilis * 6)) * 1000
        gecmis_puani = oran * config.YUZDE_TUM_GECMIS

        f15 = (son_15_donem[sayi_sutunlari].values == i).sum()
        f10 = (son_10_donem[sayi_sutunlari].values == i).sum()
        f5  = (son_5_donem[sayi_sutunlari].values == i).sum()

        yakin_puani = (f15 * config.CARPAN_15) + (f10 * config.CARPAN_10) + (f5 * config.CARPAN_5)
        yakin_puani = yakin_puani * config.YUZDE_SON_15_DONEM

        puanlar[i] += int(gecmis_puani + yakin_puani)

        # Matristen gelen anlık kuraklık verisini ekle
        puanlar[i] += int(kuraklik_haftasi[i] * config.CARPAN_KURAKLIK)

        if f5 >= 3: 
            puanlar[i] += config.CEZA_OLU_SAYI_4
            
        son_cekilis = matris[0]
        if f5 == 1 and i in son_cekilis:
            puanlar[i] += config.CEZA_CIFTE_TEKRAR
            
        if f15 == 2 and f5 == 0:
            puanlar[i] += config.PUAN_GECIKMELI_TEKRAR

    # Komşuluk ve Bölge Radarı
    son_cekilis_sayilari = matris[0]
    for sayi in son_cekilis_sayilari:
        if sayi - 1 >= 1: puanlar[sayi - 1] += config.PUAN_1_HALKA_KOMSU
        if sayi + 1 <= 90: puanlar[sayi + 1] += config.PUAN_1_HALKA_KOMSU

    for sayi in son_cekilis_sayilari:
        if sayi <= 45:
            for n in range(46, 91): puanlar[n] += int(config.PUAN_BOLGE_GECISI / 45)
        else:
            for n in range(1, 46): puanlar[n] += int(config.PUAN_BOLGE_GECISI / 45)

    for i in range(1, 91):
        puanlar[i] += config.MANUEL_PUANLAR[i]

    return puanlar