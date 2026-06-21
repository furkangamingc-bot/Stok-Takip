import streamlit as st
import pandas as pd
import os

# Verileri internet üzerinde kalıcı ve basit bir text dosyasında saklıyoruz
DOSYA_YOLU = "stok_verileri.txt"
KRITIK_SINIR = 5

def stoklari_yukle():
    if not os.path.exists(DOSYA_YOLU):
        return []
    satirlar = []
    with open(DOSYA_YOLU, "r", encoding="utf-8") as f:
        for orijinal_idx, satir in enumerate(f):
            satir = satir.strip()
            if not satir:
                continue
            p = satir.split("|")
            if len(p) >= 4:
                satirlar.append({
                    "index": orijinal_idx,
                    "ad": p[0],
                    "kat": p[1],
                    "adet": int(p[2]) if p[2].isdigit() else 0,
                    "fiyat": float(p[3]) if p[3].replace('.', '', 1).isdigit() else 0.0
                })
    return satirlar

def stok_kaydet(satirlar_listesi):
    with open(DOSYA_YOLU, "w", encoding="utf-8") as f:
        for s in satirlar_listesi:
            f.write(f"{s['ad']}|{s['kat']}|{s['adet']}|{s['fiyat']}\n")

st.set_page_config(page_title="Mobil Stok Takip", layout="wide")
st.title("📊 Profesyonel Mobil & PC Stok Yönetimi")

satirlar = stoklari_yukle()

# İSTATİSTİK HESAPLARI
toplam_cesit = len(satirlar)
toplam_adet = sum(s["adet"] for s in satirlar)
toplam_deger = sum(s["adet"] * s["fiyat"] for s in satirlar)
kritik_sayisi = sum(1 for s in satirlar if s["adet"] <= KRITIK_SINIR)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Toplam Çeşit", toplam_cesit)
col2.metric("Toplam Stok Adedi", toplam_adet)
col3.metric("Toplam Değer (TL)", f"{toplam_deger:,.2f} TL")
col4.metric("Kritik Stok (≤5)", kritik_sayisi)

st.markdown("---")

# SOL PANEL / MOBİLDE ÜST PANEL: İŞLEMLER
st.sidebar.header("🛠️ İşlem Paneli")
islem = st.sidebar.selectbox("Yapılacak İşlem", ["Ürün Ekle", "Seçili Ürünü Düzenle"])

if islem == "Ürün Ekle":
    st.sidebar.subheader("Yeni Ürün Ekle")
    ad = st.sidebar.text_input("Ürün Adı / Varyantı")
    kat = st.sidebar.text_input("Kategori")
    adet = st.sidebar.number_input("Stok Adedi", min_value=0, step=1, value=0)
    fiyat = st.sidebar.number_input("Birim Fiyatı (TL)", min_value=0.0, step=1.0, value=0.0)
    
    if st.sidebar.button("Stoka Dahil Et"):
        if ad and kat:
            satirlar.append({"ad": ad, "kat": kat, "adet": adet, "fiyat": fiyat})
            stok_kaydet(satirlar)
            st.sidebar.success("Ürün eklendi!")
            st.rerun()
        else:
            st.sidebar.error("Lütfen ad ve kategori girin!")

elif islem == "Seçili Ürünü Düzenle":
    st.sidebar.subheader("Ürün Düzenle / Sil")
    if satirlar:
        urun_isimleri = [f"{s['ad']} ({s['kat']})" for s in satirlar]
        secilen_urun_str = st.sidebar.selectbox("Düzenlenecek Ürün", urun_isimleri)
        secilen_idx = urun_isimleri.index(secilen_urun_str)
        u = satirlar[secilen_idx]
        
        yeni_ad = st.sidebar.text_input("Ürün Adı", value=u["ad"])
        yeni_kat = st.sidebar.text_input("Kategori", value=u["kat"])
        yeni_adet = st.sidebar.number_input("Yeni Stok", min_value=0, step=1, value=u["adet"])
        yeni_fiyat = st.sidebar.number_input("Yeni Fiyat (TL)", min_value=0.0, step=1.0, value=u["fiyat"])
        
        col_g, col_s = st.sidebar.columns(2)
        if col_g.button("Güncelle", use_container_width=True):
            satirlar[secilen_idx] = {"ad": yeni_ad, "kat": yeni_kat, "adet": yeni_adet, "fiyat": yeni_fiyat}
            stok_kaydet(satirlar)
            st.success("Güncellendi!")
            st.rerun()
            
        if col_s.button("Ürünü Sil", type="primary", use_container_width=True):
            satirlar.pop(secilen_idx)
            stok_kaydet(satirlar)
            st.error("Ürün silindi!")
            st.rerun()
    else:
        st.sidebar.info("Düzenlenecek ürün yok.")

# SAĞ PANEL / MOBİLDE ALT PANEL: LİSTELEME
st.subheader("📦 Akıllı Envanter Listesi")
arama = st.text_input("🔍 Ürün adına veya kategoriye göre anlık ara...")
kat_filtresi = st.selectbox("Kategori Filtresi", ["Tüm Kategoriler"] + list(set(s["kat"] for s in satirlar if s["kat"])))

# Tablo verisini hazırla
gosterilecek_veriler = []
for s in satirlar:
    if arama and arama.lower() not in s["ad"].lower() and arama.lower() not in s["kat"].lower():
        continue
    if kat_filtresi != "Tüm Kategoriler" and s["kat"] != kat_filtresi:
        continue
    
    gosterilecek_veriler.append({
        "Ürün Adı": s["ad"],
        "Kategori": s["kat"],
        "Stok Adedi": s["adet"],
        "Birim Fiyat": f"{s['fiyat']:.2f} TL",
        "Toplam Değer": f"{(s['adet'] * s['fiyat']):.2f} TL"
    })

if gosterilecek_veriler:
    df = pd.DataFrame(gosterilecek_veriler)
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Listelenecek ürün bulunamadı.")
