import sys
import os
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from motor_modulu.puan_motoru import puanlari_hesapla

def backtest_calistir(df, test_sayisi):
    """
    Geçmiş çekilişleri sanki gelecekmiş gibi test eder.
    df: Tüm çekiliş verisi (kronolojik, en yeni en altta)
    test_sayisi: Son kaç çekilişin test edileceği
    """
    if df is None or len(df) < test_sayisi + 15:
        print(f"HATA: Test için yeterli veri yok. En az {test_sayisi + 15} çekiliş gerekli.")
        return

    print("=" * 60)
    print(f"🚀 ZAMAN MAKİNESİ (BACKTEST) BAŞLATILDI")
    print(f"Son {test_sayisi} çekiliş test ediliyor... (Havuz: {config.VARSAYILAN_HAVUZ_BOYUTU})")
    print("=" * 60)

    sayi_sutunlari = ['sayı1', 'sayı2', 'sayı3', 'sayı4', 'sayı5', 'sayı6']
    basari_sayaci = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}
    toplam_dogru = 0

    total_draws = len(df)
    test_indices = range(total_draws - test_sayisi, total_draws)

    for i in test_indices:
        gercek_cekilis_df = df.iloc[:i]
        hedef_cekilis = df.iloc[i]

        nihai_puanlar = puanlari_hesapla(gercek_cekilis_df)
        if not nihai_puanlar:
            continue
            
        sirali = sorted(nihai_puanlar.items(), key=lambda x: x[1], reverse=True)
        havuz = [k for k, v in sirali[:config.VARSAYILAN_HAVUZ_BOYUTU]]
        
        gercek_sayilar = [int(hedef_cekilis[s]) for s in sayi_sutunlari if not pd.isna(hedef_cekilis[s])]
        bilinenler = set(havuz).intersection(set(gercek_sayilar))
        bilinen_sayi = len(bilinenler)
        
        basari_sayaci[bilinen_sayi] = basari_sayaci.get(bilinen_sayi, 0) + 1
        toplam_dogru += bilinen_sayi
        
        cekilis_no = int(hedef_cekilis['çekiliş no'])
        
        tarih = None
        if 'tarih' in hedef_cekilis and not pd.isna(hedef_cekilis['tarih']):
            try:
                tarih = hedef_cekilis['tarih'].strftime("%d.%m.%Y")
            except Exception:
                tarih = str(hedef_cekilis['tarih']).split()[0]
        if not tarih:
            tarih = "Bilinmiyor"
            
        print(f"[{tarih}] Çekiliş: {cekilis_no} | Havuzdaki Başarı: {bilinen_sayi}/6 | Bilinenler: {list(bilinenler) if bilinenler else '-'}")

    print("=" * 60)
    print("🎯 BACKTEST SONUÇLARI (ÖZET)")
    print("=" * 60)
    print(f"Toplam Test Edilen Çekiliş: {test_sayisi}")
    print(f"Toplam Bilinen Sayı: {toplam_dogru}")
    ortalama = toplam_dogru / test_sayisi if test_sayisi > 0 else 0
    print(f"Ortalama Başarı: {ortalama:.2f} / 6")
    print("-" * 30)
    for k in range(6, -1, -1):
        if basari_sayaci[k] > 0:
            print(f"{k} Bilen Çekiliş Sayısı : {basari_sayaci[k]}")
    print("=" * 60)
