# puan_motoru.py - Akıllı Matematiksel Analiz Motoru
import pandas as pd
import config

def puanlari_hesapla(df):
    if df is None or df.empty:
        return {i: 0 for i in range(1, 91)}

    # Tüm sayılar için sıfır puan şasisi oluştur
    puanlar = {i: 0 for i in range(1, 91)}
    
    # Excel'deki son çekilişleri dilimle
    son_15_donem = df.head(15)
    son_10_donem = df.head(10)
    son_5_donem  = df.head(5)
    son_3_donem  = df.head(3) # İvme analizi için son 3 hafta

    # Sayıların tüm geçmişteki genel çıkma frekansları (Tüm Geçmiş Terazisi)
    toplam_cekilis = len(df)
    genel_frekans = {i: 0 for i in range(1, 91)}
    for col in ['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']:
        counts = df[col].value_counts()
        for num, count in counts.items():
            if 1 <= num <= 90:
                genel_frekans[num] += count

    # =====================================================================
    # ⚡ YENİ FİLTRE 1: ONLUK BLOK KURAKLIK ANALİZİ
    # =====================================================================
    # Son 3 haftada çıkan tüm sayıları bir çuvala atalım
    son_3_hafta_sayilari = set()
    for col in ['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']:
        son_3_hafta_sayilari.update(son_3_donem[col].tolist())

    # 1-10, 11-20 ... 81-90 arası onluk blokları kontrol et
    for blok_sira in range(9):
        baslangic = (blok_sira * 10) + 1
        bitis = baslangic + 9
        
        # Bu onluk bloktan son 3 haftada hiç sayı çıkmış mı?
        bloktan_cikan_var_mi = any(num in son_3_hafta_sayilari for num in range(baslangic, bitis + 1))
        
        # Eğer blok 3 haftadır tamamen kuraksa, o bloğun tüm sayılarına kuraklık patlama dopingi ver
        if not bloktan_cikan_var_mi:
            for num in range(baslangic, bitis + 1):
                puanlar[num] += config.PUAN_ONLUK_KURAKLIK_BONUSU

    # =====================================================================
    # ANA PUANLAMA DÖNGÜSÜ
    # =====================================================================
    for i in range(1, 91):
        # 1. Tüm Geçmiş Terazisi Skoru
        oran = (genel_frekans[i] / (toplam_cekilis * 6)) * 1000
        gecmis_puani = oran * config.YUZDE_TUM_GECMIS

        # 2. Yakın Dönem İstatistikleri
        f15 = sum(son_15_donem[['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']].values.flatten() == i)
        f10 = sum(son_10_donem[['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']].values.flatten() == i)
        f5  = sum(son_5_donem[['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']].values.flatten() == i)
        f3  = sum(son_3_donem[['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']].values.flatten() == i)

        yakin_puani = (f15 * config.CARPAN_15) + (f10 * config.CARPAN_10) + (f5 * config.CARPAN_5)
        yakin_puani = yakin_puani * config.YUZDE_SON_15_DONEM

        # İki ana teraziyi birleştir
        puanlar[i] += int(gecmis_puani + yakin_puani)

        # 3. Kuraklık Çarpanı (Sayı kaç haftadır çıkmıyor?)
        kuraklik_haftasi = 0
        for idx, row in df.iterrows():
            if i in row[['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']].values:
                break
            kuraklik_haftasi += 1
        puanlar[i] += int(kuraklik_haftasi * config.CARPAN_KURAKLIK)

        # 4. Standart Filtreler (Gecikmeli tekrar ve Ölümcül Cezalar)
        if f5 >= 3: 
            puanlar[i] += config.CEZA_OLU_SAYI_4
        if f5 == 1 and i in df.iloc[0][['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']].values:
            puanlar[i] += config.CEZA_CIFTE_TEKRAR
        if f15 == 2 and f5 == 0:
            puanlar[i] += config.PUAN_GECIKMELI_TEKRAR

        # =====================================================================
        # ⚡ YENİ FİLTRE 2: KİNETİK İVME / MOMENTUM ANALİZİ
        # =====================================================================
        # Sayı son 15 haftada uykudayken (en fazla 1 kez çıkmışken) son 3 haftada atağa kalktıysa (2 kez çıktıysa)
        if f15 <= 1 and f3 >= 2:
            puanlar[i] += config.PUAN_KINETIK_IVME_BONUSU

    # 5. Komşuluk Radarı Filtresi
    son_cekilis = df.iloc[0][['Sayı_1', 'Sayı_2', 'Sayı_3', 'Sayı_4', 'Sayı_5', 'Sayı_6']].values
    for sayi in son_cekilis:
        if sayi - 1 >= 1: puanlar[sayi - 1] += config.PUAN_1_HALKA_KOMSU
        if sayi + 1 <= 90: puanlar[sayi + 1] += config.PUAN_1_HALKA_KOMSU

    # 6. Bölge Geçiş Bonusu
    for sayi in son_cekilis:
        if sayi <= 45:
            for n in range(46, 91): puanlar[n] += int(config.PUAN_BOLGE_GECISI / 45)
        else:
            for n in range(1, 46): puanlar[n] += int(config.PUAN_BOLGE_GECISI / 45)

    # 7. Şefin Panelden Verdiği Canlı Manuel Puanları Ekle
    for i in range(1, 91):
        puanlar[i] += config.MANUEL_PUANLAR[i]

    return puanlar