# ⚡ Proje 2.1: EV AC/DC Şarj Süresi ve Kablo Kesit Hesaplayıcısı

Elektrikli araçların (EV) AC ve DC şarj sürelerini hesaplayan ve **IEC 60364-7-722** standartları doğrultusunda uygun bakır iletken kablo kesitini belirleyen Python & Streamlit tabanlı mühendislik uygulaması.

Canlı Uygulama:https://sarj-hesaplayici-o9v4jvkydvpnwqutx9tjhn.streamlit.app/

## 🎓 Akademik Bilgiler

* **Üniversite:** Bursa Uludağ Üniversitesi Gemlik Asım Kocabıyık MYO
* **Bölüm:** Hibrit ve Elektrikli Taşıt Teknolojileri
* **Ders:** Hibrit ve Elektrikli Taşıt Teknolojileri
* **Hazırlayanlar:** Doğukan Emir KARAKADILAR (332680001) Ahmet Bahadır YILMAZ (332680003)
* **Proje Kodu:** Proje 2.1

## 🚀 Özellikler

* **Araç Veri Yönetimi:** `ev_data.csv` (Open-EV-Data uyumlu) üzerinden araç batarya kapasitesi (kWh) ve maksimum AC/DC şarj gücü verilerini okuma veya manuel veri girişi yapabilme.
* **Şarj Süresi Hesaplama:** Başlangıç ve hedef batarya doluluk oranlarına (% SoC) ve sistem verimliliğine (%90) göre tahmini şarj süresini hesaplama.
* **AC ve DC Mod Desteği:** Tek fazlı (Monofaze - 230V), üç fazlı (Trifaze - 400V) AC ve yüksek güçlü DC şarj senaryoları için akım hesabı.
* **Kablo Kesiti ve Gerilim Düşümü Analizi:** Girilen kablo mesafesine göre **%3 gerilim düşümü** sınırını aşmayan en uygun standart bakır iletken kesitini ($\text{mm}^2$) belirleme ve doğrulama.

## 🛠️ Kullanılan Teknolojiler

* **Python 3.x**
* **Streamlit** (Web arayüzü)
* **Pandas** (Veri işleme ve CSV yönetimi)

## 📂 Proje Yapısı

```text
proje-2-1-ev-sarj-hesaplayici/
├── app.py              # Ana Streamlit arayüzü ve hesaplama motoru
├── ev_data.csv         # Elektrikli araç batarya ve şarj kapasitesi veri seti
├── requirements.txt    # Gerekli Python kütüphaneleri
└── README.md           # Proje dokümantasyonu
