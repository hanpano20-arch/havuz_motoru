# config.py - Tüm Sistem Ayarları ve Manuel Puan Odası (Faal / Çalışan Sürüm)

YUZDE_SON_15_DONEM = 60
YUZDE_TUM_GECMIS = 40

CARPAN_15 = 2.0
CARPAN_10 = 3.0
CARPAN_5 = 4.0
CARPAN_KURAKLIK = 2.0

PUAN_1_HALKA_KOMSU = 8
PUAN_GECIKMELI_TEKRAR = 15
PUAN_BOLGE_GECISI = 10

# Cezaları hafifletmiştik, aynen koruyoruz
CEZA_OLU_SAYI_4 = -15
CEZA_CIFTE_TEKRAR = -5

# Bonus / ek filtre sabitleri
# (puan_motoru.py içinde referans ediliyor; yoksa AttributeError üretir)
PUAN_ONLUK_KURAKLIK_BONUSU = 10
PUAN_KINETIK_IVME_BONUSU = 20

VARSAYILAN_HAVUZ_BOYUTU = 25

# 90 Sayı İçin Manuel Müdahale Odası
MANUEL_PUANLAR = {i: 0 for i in range(1, 91)}
