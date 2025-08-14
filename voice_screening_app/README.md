# 🎙️ Ses Patolojisi Ön Tarama ve Takip (Prototip)

Bu proje, telefondan/PC'den **ses kaydı yükleyip** akustik analiz (F0, jitter, shimmer, HNR) yapan ve **anamnez formu** ile birlikte **ön değerlendirme** oluşturan **Streamlit** tabanlı bir prototiptir.

> **Önemli:** Bu yazılım **tanı koymaz**. Sadece ön tarama ve eğitim amaçlıdır. Şüpheli durumlarda KBB uzmanına başvurun.

## 🚀 Kurulum ve Çalıştırma

1) Python 3.10+ kurulu olduğundan emin olun.  
2) Projeyi bir klasöre çıkarın ve terminalde o klasöre gidin.  
3) Gerekli paketleri yükleyin:

```bash
pip install -r requirements.txt
```

> Not: `parselmouth` bazı sistemlerde ek bağımlılıklar isteyebilir. Eğer kurulumda sorun yaşarsanız alternatif olarak jitter/shimmer/HNR hesaplarını atlayacak şekilde kodu basitleştirebilirsiniz veya sisteminize Praat/portaudio bağımlılıklarını ekleyin.

4) Uygulamayı başlatın:

```bash
streamlit run app.py
```

5) Tarayıcıda açılan sayfada **WAV/MP3** dosyanızı yükleyip analizi başlatın.

## 🧠 Nasıl Çalışır?

- **Praat (Parselmouth)** ile F0, jitter, shimmer ve HNR ölçülür.  
- **Librosa** ile ek spektro-temporal özellikler çıkarılır.  
- Basit bir **kural tabanlı risk skoru** ve **artikülasyon vs. fonasyon** olasılık sınıflaması yapılır.  
- Anamnez formu sayesinde yönlendirme metni oluşturulur.  
- Sonuçlar JSON raporu olarak indirilebilir.

## 📌 Sınırlamalar

- Eşik değerler örnektir; klinik popülasyon için doğrulanmamıştır.  
- Ortam gürültüsü ve kayıt kalitesi sonuçları etkiler.  
- Model **makine öğrenmesi** içermez; basit kurallarla prototip amaçlıdır.

## 📄 Lisans

MIT (örnek/prototip).