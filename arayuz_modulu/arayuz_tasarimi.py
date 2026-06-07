import customtkinter as ctk
import sys
import os
import io

# =====================================================================
# 🛠️ ŞEFİN ANA AYAR VİDASI 
# =====================================================================
BUTON_HIZI_MILISANIYE = 25
# =====================================================================

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from veri_modulu.veri_okuyucu import excelden_verileri_cek
from motor_modulu.puan_motoru import puanlari_hesapla
from motor_modulu.backtest_motoru import backtest_calistir

ctk.set_appearance_mode("dark")  
ctk.set_default_color_theme("blue") 

class LotoPaneli(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Endüstriyel Loto Analiz Merkezi v3.4 - Yüksek Performans")
        self.geometry("1000x850")

        self.baslik_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.baslik_frame.pack(pady=10)
        
        self.baslik = ctk.CTkLabel(self.baslik_frame, text="LOTO ANALİZ MOTORU", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"))
        self.baslik.pack()
        self.alt_baslik = ctk.CTkLabel(self.baslik_frame, text="ENDÜSTRİYEL KONTROL PANELİ & CANLI RADAR", font=ctk.CTkFont(family="Segoe UI", size=12), text_color="#777777")
        self.alt_baslik.pack()

        self.sekmeler = ctk.CTkTabview(self, width=950, height=720, corner_radius=15)
        self.sekmeler.pack(pady=5, padx=20, fill="both", expand=True)

        self.tab_ana = self.sekmeler.add("🚀 Motor & Test (Ana Ekran)")
        self.tab_ayarlar = self.sekmeler.add("⚙️ Detaylı Filtreler")
        self.tab_manuel = self.sekmeler.add("🎯 Canlı Sayı Radarı")

        self.sayi_butonlari = {}
        self.secili_sayi = None
        
        self.loop_id = None
        self.hiz_asama = 0
        self.aktif_bitis_fonksiyonu = None # Parmağı çekince tetiklenecek eylem
        self.zaman_makinesi_degeri = 50 

        # RAM Değişkenleri (Motoru yormamak için anlık görsel hafıza)
        self.aktif_gercek_skor = 0
        self.aktif_senin_puan = 0
        self.aktif_toplam_skor = 0

        self.ana_ekrani_kur()
        self.ayarlar_ekranini_kur()
        self.interaktif_haritayi_kur()
        
        self.radari_canli_boya()

    def ana_ekrani_kur(self):
        self.terazi_frame = ctk.CTkFrame(self.tab_ana, corner_radius=10)
        self.terazi_frame.pack(pady=10, padx=20, fill="x")
        self.slider_label = ctk.CTkLabel(self.terazi_frame, text=f"Tüm Geçmiş: %{config.YUZDE_TUM_GECMIS}   |   Yakın Dönem: %{config.YUZDE_SON_15_DONEM}", font=ctk.CTkFont(size=14, weight="bold"))
        self.slider_label.pack(pady=10)
        self.slider = ctk.CTkSlider(self.terazi_frame, from_=0, to=100, command=self.terazi_guncelle)
        self.slider.set(config.YUZDE_SON_15_DONEM) 
        self.slider.pack(pady=10, padx=30, fill="x")

        self.havuz_ayar_frame = ctk.CTkFrame(self.tab_ana, fg_color="transparent")
        self.havuz_ayar_frame.pack(pady=5)
        ctk.CTkLabel(self.havuz_ayar_frame, text="Hedef Havuz Boyutu:", font=ctk.CTkFont(size=15, weight="bold")).grid(row=0, column=0, padx=10)
        
        btn_eksi = ctk.CTkButton(self.havuz_ayar_frame, text="-", width=40, font=ctk.CTkFont(size=18, weight="bold"))
        btn_eksi.grid(row=0, column=1, padx=5)
        # Bırakıldığında radarı boya emri verdik
        btn_eksi.bind("<ButtonPress-1>", lambda e: self.basili_tutma_baslat(self.havuz_boyutu_degistir, -1, self.radari_canli_boya))
        btn_eksi.bind("<ButtonRelease-1>", lambda e: self.basili_tutma_bitir())

        self.havuz_lbl = ctk.CTkLabel(self.havuz_ayar_frame, text=str(config.VARSAYILAN_HAVUZ_BOYUTU), font=ctk.CTkFont(size=18, weight="bold"), text_color="#1f6aa5")
        self.havuz_lbl.grid(row=0, column=2, padx=10)

        btn_arti = ctk.CTkButton(self.havuz_ayar_frame, text="+", width=40, font=ctk.CTkFont(size=18, weight="bold"))
        btn_arti.grid(row=0, column=3, padx=5)
        btn_arti.bind("<ButtonPress-1>", lambda e: self.basili_tutma_baslat(self.havuz_boyutu_degistir, 1, self.radari_canli_boya))
        btn_arti.bind("<ButtonRelease-1>", lambda e: self.basili_tutma_bitir())

        self.buton_frame = ctk.CTkFrame(self.tab_ana, fg_color="transparent")
        self.buton_frame.pack(pady=10)
        self.hesapla_btn = ctk.CTkButton(self.buton_frame, text="Sistemi Çalıştır (Havuz Üret)", height=50, width=250, font=ctk.CTkFont(size=16, weight="bold"), command=self.motoru_tetikle)
        self.hesapla_btn.grid(row=0, column=0, padx=10)
        
        self.backtest_btn = ctk.CTkButton(self.buton_frame, text="Zaman Makinesi (Test Et)", height=50, width=250, fg_color="#ea580c", hover_color="#c2410c", font=ctk.CTkFont(size=16, weight="bold"), command=self.zaman_makinesi_paneli_ac)
        self.backtest_btn.grid(row=0, column=1, padx=10)

        self.ana_ekran_alt_panel = ctk.CTkFrame(self.tab_ana, height=90, corner_radius=12, fg_color="#1e293b")
        self.ana_ekran_alt_panel.pack(pady=10, padx=20, fill="x")
        
        self.ana_panel_lbl = ctk.CTkLabel(self.ana_ekran_alt_panel, text="Raporlama ve test ayarları için yukarıdan bir işlem seçin...", font=ctk.CTkFont(size=14), text_color="#94a3b8")
        self.ana_panel_lbl.pack(pady=30)

        self.zm_kontrol_frame = ctk.CTkFrame(self.ana_ekran_alt_panel, fg_color="transparent")
        
        self.btn_zm_eksi = ctk.CTkButton(self.zm_kontrol_frame, text="<", width=50, height=35, font=ctk.CTkFont(size=18, weight="bold"), fg_color="#ef4444", hover_color="#dc2626")
        self.btn_zm_eksi.grid(row=0, column=0, padx=15)
        self.btn_zm_eksi.bind("<ButtonPress-1>", lambda e: self.basili_tutma_baslat(self.zm_degeri_degistir, -1))
        self.btn_zm_eksi.bind("<ButtonRelease-1>", lambda e: self.basili_tutma_bitir())

        self.zm_deger_lbl = ctk.CTkLabel(self.zm_kontrol_frame, text=f"Test Edilecek Çekiliş: {self.zaman_makinesi_degeri}", font=ctk.CTkFont(size=16, weight="bold"), text_color="#f8fafc")
        self.zm_deger_lbl.grid(row=0, column=1, padx=20)

        self.btn_zm_arti = ctk.CTkButton(self.zm_kontrol_frame, text=">", width=50, height=35, font=ctk.CTkFont(size=18, weight="bold"), fg_color="#22c55e", hover_color="#16a34a")
        self.btn_zm_arti.grid(row=0, column=2, padx=15)
        self.btn_zm_arti.bind("<ButtonPress-1>", lambda e: self.basili_tutma_baslat(self.zm_degeri_degistir, 1))
        self.btn_zm_arti.bind("<ButtonRelease-1>", lambda e: self.basili_tutma_bitir())

        self.btn_zm_baslat = ctk.CTkButton(self.zm_kontrol_frame, text="ZAMAN MAKİNESİNİ ÇALIŞTIR", width=220, height=35, font=ctk.CTkFont(size=14, weight="bold"), fg_color="#ea580c", hover_color="#c2410c", command=self.backtest_tetikle)
        self.btn_zm_baslat.grid(row=0, column=3, padx=30)

        self.sonuc_kutusu = ctk.CTkTextbox(self.tab_ana, width=880, height=240, font=ctk.CTkFont(size=14), corner_radius=10)
        self.sonuc_kutusu.pack(pady=10, padx=10, fill="both", expand=True)
        self.sonuc_kutusu.insert("0.0", "Sistem hazır. Yüksek performanslı 'RAM Ön Bellek' motoru devrede!\n")

    def zaman_makinesi_paneli_ac(self):
        self.ana_panel_lbl.pack_forget()
        self.zm_kontrol_frame.pack(pady=25)

    def zm_degeri_degistir(self, miktar):
        yeni = self.zaman_makinesi_degeri + miktar
        if yeni >= 1:
            self.zaman_makinesi_degeri = yeni
            self.zm_deger_lbl.configure(text=f"Test Edilecek Çekiliş: {self.zaman_makinesi_degeri}")

    def backtest_tetikle(self):
        self.sonuc_kutusu.delete("0.0", "end")
        self.sonuc_kutusu.insert("end", f"⏳ Zaman makinesi {self.zaman_makinesi_degeri} çekiliş için çalışıyor...\n\n")
        self.update()
        df = excelden_verileri_cek("loto_verileri.xlsx")
        if df is None: return
        eski_stdout = sys.stdout
        yeni_stdout = io.StringIO()
        sys.stdout = yeni_stdout
        backtest_calistir(df, self.zaman_makinesi_degeri)
        sys.stdout = eski_stdout
        self.sonuc_kutusu.insert("end", yeni_stdout.getvalue())
        self.sonuc_kutusu.see("end")

    def havuz_boyutu_degistir(self, miktar):
        yeni_boyut = config.VARSAYILAN_HAVUZ_BOYUTU + miktar
        if 10 <= yeni_boyut <= 90:
            config.VARSAYILAN_HAVUZ_BOYUTU = yeni_boyut
            self.havuz_lbl.configure(text=str(config.VARSAYILAN_HAVUZ_BOYUTU))
            # Ağır hesaplama söküldü, basili_tutma_bitir halledecek.

    def terazi_guncelle(self, deger):
        yakin = int(deger)
        gecmis = 100 - yakin
        self.slider_label.configure(text=f"Tüm Geçmiş: %{gecmis}   |   Yakın Dönem: %{yakin}")
        config.YUZDE_SON_15_DONEM = yakin
        config.YUZDE_TUM_GECMIS = gecmis
        self.radari_canli_boya()

    def motoru_tetikle(self):
        self.sonuc_kutusu.delete("0.0", "end")
        self.sonuc_kutusu.insert("end", "⚙️ Motor çalışıyor, Excel'den veriler çekilip analiz ediliyor...\n")
        self.update() 
        df = excelden_verileri_cek("loto_verileri.xlsx")
        if df is None: return
        puanlar = puanlari_hesapla(df)
        sirali = sorted(puanlar.items(), key=lambda x: x[1], reverse=True)
        self.sonuc_kutusu.insert("end", f"\n🏆 YENİ ÇEKİLİŞ İÇİN İLK {config.VARSAYILAN_HAVUZ_BOYUTU} (HAVUZ ADAYLARI)\n")
        self.sonuc_kutusu.insert("end", "-" * 65 + "\n")
        havuz_sayilari = []
        for sira, (sayi, puan) in enumerate(sirali[:config.VARSAYILAN_HAVUZ_BOYUTU], 1):
            self.sonuc_kutusu.insert("end", f"{sira:02d}. Sıra -> Sayı: {sayi:02d}  |  Skor: {puan}\n")
            havuz_sayilari.append(str(sayi))
        self.sonuc_kutusu.insert("end", "\n" + "=" * 65 + "\n")
        self.sonuc_kutusu.insert("end", f"ÜRETİLEN HAVUZ: {', '.join(havuz_sayilari)}\n")
        self.sonuc_kutusu.see("end")
        self.radari_canli_boya()

    def ayarlar_ekranini_kur(self):
        baslik = ctk.CTkLabel(self.tab_ayarlar, text="Hassas Filtre Kalibrasyonları", font=ctk.CTkFont(size=18, weight="bold"))
        baslik.pack(pady=10)
        
        self.komsu_lbl = ctk.CTkLabel(self.tab_ayarlar, text=f"Komşuluk Radarı Puanı: {config.PUAN_1_HALKA_KOMSU}")
        self.komsu_lbl.pack(pady=5)
        komsu_slider = ctk.CTkSlider(self.tab_ayarlar, from_=0, to=20, command=lambda v: self.ayar_guncelle("komsu", v))
        komsu_slider.set(config.PUAN_1_HALKA_KOMSU)
        komsu_slider.pack(pady=5, padx=20, fill="x")

        self.kuraklik_lbl = ctk.CTkLabel(self.tab_ayarlar, text=f"Kuraklık Ana Çarpanı: {config.CARPAN_KURAKLIK}")
        self.kuraklik_lbl.pack(pady=5)
        kuraklik_slider = ctk.CTkSlider(self.tab_ayarlar, from_=0.0, to=5.0, command=lambda v: self.ayar_guncelle("kuraklik", v))
        kuraklik_slider.set(config.CARPAN_KURAKLIK)
        kuraklik_slider.pack(pady=5, padx=20, fill="x")

        self.gecikmeli_lbl = ctk.CTkLabel(self.tab_ayarlar, text=f"Gecikmeli Tekrar Bonusu: {config.PUAN_GECIKMELI_TEKRAR}")
        self.gecikmeli_lbl.pack(pady=5)
        gecikmeli_slider = ctk.CTkSlider(self.tab_ayarlar, from_=0, to=50, command=lambda v: self.ayar_guncelle("gecikmeli", v))
        gecikmeli_slider.set(config.PUAN_GECIKMELI_TEKRAR)
        gecikmeli_slider.pack(pady=5, padx=20, fill="x")

        self.bolge_lbl = ctk.CTkLabel(self.tab_ayarlar, text=f"Bölge Dengeleme Bonusu: {config.PUAN_BOLGE_GECISI}")
        self.bolge_lbl.pack(pady=5)
        bolge_slider = ctk.CTkSlider(self.tab_ayarlar, from_=0, to=50, command=lambda v: self.ayar_guncelle("bolge", v))
        bolge_slider.set(config.PUAN_BOLGE_GECISI)
        bolge_slider.pack(pady=5, padx=20, fill="x")

    def ayar_guncelle(self, tur, deger):
        if tur == "komsu":
            config.PUAN_1_HALKA_KOMSU = int(deger)
            self.komsu_lbl.configure(text=f"Komşuluk Radarı Puanı: {int(deger)}")
        elif tur == "kuraklik":
            config.CARPAN_KURAKLIK = round(deger, 1)
            self.kuraklik_lbl.configure(text=f"Kuraklık Ana Çarpanı: {round(deger, 1)}")
        elif tur == "gecikmeli":
            config.PUAN_GECIKMELI_TEKRAR = int(deger)
            self.gecikmeli_lbl.configure(text=f"Gecikmeli Tekrar Bonusu: {int(deger)}")
        elif tur == "bolge":
            config.PUAN_BOLGE_GECISI = int(deger)
            self.bolge_lbl.configure(text=f"Bölge Dengeleme Bonusu: {int(deger)}")
        self.radari_canli_boya()

    # --- RADAR SEKMESİ ---
    def interaktif_haritayi_kur(self):
        baslik = ctk.CTkLabel(self.tab_manuel, text="CANLI SAYI RADARI\n(Ok Tuşlarına Basılı Tutarak Kasmadan 1'er Puan İnce Ayar Yap)", font=ctk.CTkFont(size=14, weight="bold"))
        baslik.pack(pady=5)

        self.grid_frame = ctk.CTkFrame(self.tab_manuel, fg_color="transparent")
        self.grid_frame.pack(pady=5)

        for i in range(1, 91):
            r = (i - 1) // 10
            c = (i - 1) % 10
                
            btn = ctk.CTkButton(
                self.grid_frame, text=str(i), width=68, height=42, corner_radius=6,
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                command=lambda num=i: self.sayi_secildi(num)
            )
            btn.grid(row=r, column=c, padx=2, pady=2)
            self.sayi_butonlari[i] = btn

        self.ayar_paneli = ctk.CTkFrame(self.tab_manuel, height=140, corner_radius=12, fg_color="#1e293b")
        self.ayar_paneli.pack(pady=10, padx=20, fill="x")

        self.panel_lbl = ctk.CTkLabel(self.ayar_paneli, text="Müdahale etmek istediğiniz sayıya tıklayın...", font=ctk.CTkFont(size=14), text_color="#94a3b8")
        self.panel_lbl.pack(pady=50)

        self.kontrol_frame = ctk.CTkFrame(self.ayar_paneli, fg_color="transparent")
        
        self.ust_ayar_subframe = ctk.CTkFrame(self.kontrol_frame, fg_color="transparent")
        self.ust_ayar_subframe.pack(pady=5)
        
        self.btn_layers_eksi = ctk.CTkButton(self.ust_ayar_subframe, text="<", width=50, height=35, font=ctk.CTkFont(size=18, weight="bold"), fg_color="#ef4444", hover_color="#dc2626")
        self.btn_layers_eksi.grid(row=0, column=0, padx=20)
        # Bırakıldığı an radarı boyaması için 3. parametreyi verdik
        self.btn_layers_eksi.bind("<ButtonPress-1>", lambda e: self.basili_tutma_baslat(self.manuel_puan_degistir, -1, self.radari_canli_boya))
        self.btn_layers_eksi.bind("<ButtonRelease-1>", lambda e: self.basili_tutma_bitir())

        self.secili_sayi_baslik = ctk.CTkLabel(self.ust_ayar_subframe, text="SAYI: --", font=ctk.CTkFont(size=20, weight="bold"), text_color="#3b8ed0")
        self.secili_sayi_baslik.grid(row=0, column=1, padx=20)

        self.btn_layers_arti = ctk.CTkButton(self.ust_ayar_subframe, text=">", width=50, height=35, font=ctk.CTkFont(size=18, weight="bold"), fg_color="#22c55e", hover_color="#16a34a")
        self.btn_layers_arti.grid(row=0, column=2, padx=20)
        self.btn_layers_arti.bind("<ButtonPress-1>", lambda e: self.basili_tutma_baslat(self.manuel_puan_degistir, 1, self.radari_canli_boya))
        self.btn_layers_arti.bind("<ButtonRelease-1>", lambda e: self.basili_tutma_bitir())

        self.alt_gosterge_subframe = ctk.CTkFrame(self.kontrol_frame, fg_color="transparent")
        self.alt_gosterge_subframe.pack(pady=5)
        
        self.lbl_gercek_skor = ctk.CTkLabel(self.alt_gosterge_subframe, text="Gerçek Skor: 0", font=ctk.CTkFont(size=14), text_color="#94a3b8")
        self.lbl_gercek_skor.grid(row=0, column=0, padx=20)
        
        self.lbl_benim_ekledigim = ctk.CTkLabel(self.alt_gosterge_subframe, text="Benim Eklediğim: 0", font=ctk.CTkFont(size=14), text_color="#e2e8f0")
        self.lbl_benim_ekledigim.grid(row=0, column=1, padx=20)
        
        self.lbl_yeni_toplam = ctk.CTkLabel(self.alt_gosterge_subframe, text="Yeni Toplam Skor: 0", font=ctk.CTkFont(size=15, weight="bold"), text_color="#f59e0b")
        self.lbl_yeni_toplam.grid(row=0, column=2, padx=20)

    # === YENİ NESİL KASMAYAN ZAMANLAYICI ===
    def basili_tutma_baslat(self, fonksiyon, yön, bitis_fonksiyonu=None):
        self.hiz_asama = 0
        self.aktif_bitis_fonksiyonu = bitis_fonksiyonu
        self.basili_tutma_dongusu(fonksiyon, yön)

    def basili_tutma_dongusu(self, fonksiyon, yön):
        fonksiyon(yön)
        self.hiz_asama += 1
        
        if self.hiz_asama < 5: bekleme = BUTON_HIZI_MILISANIYE * 8
        elif self.hiz_asama < 15: bekleme = BUTON_HIZI_MILISANIYE * 3
        else: bekleme = BUTON_HIZI_MILISANIYE
            
        self.loop_id = self.after(bekleme, lambda: self.basili_tutma_dongusu(fonksiyon, yön))

    def basili_tutma_bitir(self):
        if self.loop_id:
            self.after_cancel(self.loop_id)
            self.loop_id = None
        # Fare bırakıldığı an bekleyen ağır işlemi (haritayı boyamayı) TEK SEFERDE yap!
        if self.aktif_bitis_fonksiyonu:
            self.aktif_bitis_fonksiyonu()
            self.aktif_bitis_fonksiyonu = None

    def sayi_secildi(self, num):
        self.secili_sayi = num
        self.panel_lbl.pack_forget()
        self.kontrol_frame.pack(pady=15)
        
        # Sayı ilk seçildiğinde verileri 1 kere çekip Hafızaya (RAM) alıyoruz
        df = excelden_verileri_cek("loto_verileri.xlsx")
        if df is not None:
            canli_puanlar = puanlari_hesapla(df)
            self.aktif_toplam_skor = canli_puanlar[num]
            self.aktif_senin_puan = config.MANUEL_PUANLAR[num]
            self.aktif_gercek_skor = self.aktif_toplam_skor - self.aktif_senin_puan
            
        self.gorsel_rakamlari_guncelle()

    def manuel_puan_degistir(self, miktar):
        if self.secili_sayi is None: return
        
        # Sadece sistemin hafızasındaki (RAM'deki) değişkenleri değiştir (HIZ: 0.001 milisaniye)
        config.MANUEL_PUANLAR[self.secili_sayi] += miktar
        self.aktif_senin_puan += miktar
        self.aktif_toplam_skor += miktar
        
        # Yazıyı güncelle ama KESİNLİKLE Excel okuma motorunu tetikleme!
        self.gorsel_rakamlari_guncelle()

    def gorsel_rakamlari_guncelle(self):
        # İşlemciyi yormayan anlık görsel tazeleme
        self.secili_sayi_baslik.configure(text=f"SAYI: {self.secili_sayi:02d}")
        self.lbl_gercek_skor.configure(text=f"Gerçek Skor: {self.aktif_gercek_skor}")
        self.lbl_benim_ekledigim.configure(text=f"Benim Eklediğim: {self.aktif_senin_puan}")
        self.lbl_yeni_toplam.configure(text=f"Yeni Toplam Skor: {self.aktif_toplam_skor}")

    def radari_canli_boya(self):
        # Bu ağır fonksiyon SADECE sen parmağını butondan çekince 1 KERE çalışacak!
        df = excelden_verileri_cek("loto_verileri.xlsx")
        if df is None: return
        canli_puanlar = puanlari_hesapla(df)
        if not canli_puanlar: return
        
        sirali_sayilar = sorted(canli_puanlar.items(), key=lambda x: x[1], reverse=True)
        havuzdaki_sayilar = [sayi for sayi, puan in sirali_sayilar[:config.VARSAYILAN_HAVUZ_BOYUTU]]

        for i in range(1, 91):
            if i not in self.sayi_butonlari: continue
            btn = self.sayi_butonlari[i]
            
            if i in havuzdaki_sayilar:
                btn.configure(fg_color="#ea580c", hover_color="#c2410c", text_color="#ffffff")
            else:
                btn.configure(fg_color="#334155", hover_color="#1e293b", text_color="#94a3b8")

def arayuzu_baslat():
    app = LotoPaneli()
    app.mainloop()