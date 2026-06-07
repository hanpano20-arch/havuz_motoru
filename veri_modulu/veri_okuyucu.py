import pandas as pd
import os

def excelden_verileri_cek(dosya_yolu="loto_verileri.xlsx"):
    """
    Excel'den veriyi okur, temizler ve saf Pandas DataFrame olarak sunar.
    Zaman Makinesi (Backtest) bu veriyi alıp istediği tarihten kesecektir.
    """
    try:
        if not os.path.exists(dosya_yolu):
            print(f"❌ HATA: '{dosya_yolu}' bulunamadı! Ana klasörde (main.py ile yan yana) olduğundan emin ol.")
            return None

        df = pd.read_excel(dosya_yolu)
        df.columns = df.columns.str.strip()
        df.columns = df.columns.str.strip() # Boşlukları temizle

        beklenen_sutunlar = ['çekiliş no', 'sayı1', 'sayı2', 'sayı3', 'sayı4', 'sayı5', 'sayı6', 'joker', 'tarih']
        for sutun in beklenen_sutunlar:
            if sutun not in df.columns:
                print(f"❌ HATA: Excel'de '{sutun}' sütunu eksik veya adı yanlış!")
                return None

        df['tarih'] = pd.to_datetime(df['tarih'], format='%d.%m.%Y', errors='coerce')
        
        # KRONOLOJİK DİZİLİM: En eski tarih en üstte (index 0) olacak şekilde diz
        df = df.sort_values(by='tarih', ascending=True).reset_index(drop=True)
        
        print(f"✅ Veri Okuyucu: {len(df)} çekiliş başarıyla yüklendi.")
        return df

    except Exception as e:
        print(f"❌ Kritik Okuma Hatası: {e}")
        return None