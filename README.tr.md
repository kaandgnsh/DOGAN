# DOGAN

**Dynamic Open-ended General Ability Navigator**
*Human-independent Machine Intelligence Evaluation*
(İnsandan Bağımsız Makine Zekâsı Değerlendirmesi)

Akademik başlık: **DOGAN: Beyond Human Baselines — An Open-Ended Framework
for Measuring Machine Intelligence**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24905054.svg)](https://doi.org/10.5281/zenodo.24905054)

[English](README.md)

> **Durum: araştırma prototipi, v0.1.0 Research Preview.** Komut satırı aracı bu
> depodan çalıştırılabilir. Referans ajan deneyleri ve model pilotları deney
> kayıtlarında yer alıyor. DOGAN deneysel bir ölçüm aracı.

## Fikir

Yapay zekâ değerlendirmelerinin çoğu, bir sistemi insanlarla ya da sabit soru
setleriyle karşılaştırır. DOGAN ise sistemin kendisi için yeni olan
ortamlarda, beyan edilmiş kaynaklar altında neyi **keşfedebildiğini,
öğrenebildiğini, genelleyebildiğini ve doğrulanabilir biçimde
başarabildiğini** sorar. İnsan performansı yardımcı veri olarak toplanabilir.
Ancak ölçümü ölçeklemek, normalleştirmek veya sınırlamak için asla
kullanılmaz.

Her zekâ puanı, örneklediği görev dağılımına bağlıdır (No Free Lunch; Leike
ve Hutter 2015). Bu yüzden DOGAN görev ailelerini açıkça belirtir ve bunların
ötesinde bir iddiada bulunmaz.

## Araştırma sorusu (v0.x)

Çözücü-sertifikalı yapısal zorluk ölçekleri üzerinde, kaynağa koşullu
kapasite sınırları, tohum → yapı → üretici genelleme hiyerarşisi boyunca
raporlandığında, görülmemiş görevlerdeki başarıyı düz doğruluktan, örnek
büyüklüğünden ve rubrikle etiketlenmiş görev taleplerinden daha iyi tahmin
ediyor mu?

Etmiyorsa proje bunu raporlayacak.

## Neden?

- **Biçimsel doğrulama.** Kepler sanısının (Flyspeck) ve Dört Renk Teoremi'nin
  biçimsel ispatları var. Schur Number Five'ın doğrulanmış ispatı 2
  petabayt; bunu hiçbir insan okuyamaz, ama doğrulayıcı onaylar. Bir yapay
  zekâ Riemann hipotezini insanların izleyemeyeceği ama Lean'in doğruladığı
  bir ispatla çözse, başarı geçerli olur. Bu, bir düşünce deneyidir.
- **İnsan verisi tavan değil.** AlphaGo Zero, Go'yu insan bilgisi olmadan
  öğrendi. AlphaZero satranç, shogi ve Go'da uzman programları yendi.
- **İnsan tasarımlarının ötesi.** AlphaTensor, 4×4 matris çarpımında
  Strassen'in 50 yıllık yöntemini geçti. AlphaDev'in sıralama rutinleri
  LLVM'ye girdi.
- **Ama tek süper-insan beceri genel zekâ değildir.** Süper-insan Go
  yapay zekâsı KataGo, insan uzmanların da uygulayabildiği saldırgan bir
  stratejiye %97'den fazla oranda yeniliyor. ARC-AGI-3'te ileri modeller, insanların çözdüğü ortamlarda %1'in
  altında kalıyor.

Kaynaklar ve dersler: `research/MOTIVATING_CASES.md`.

## M01'in temel bulguları

- Yönergedeki fikirlerin çoğu daha önce yayımlanmış. Bunlar arasında
  Hernández-Orallo ve Dowe 2010 (anytime test), ADeLe 2025, METR zaman ufku ve
  ARC-AGI-3 var. DOGAN'ın olası katkısı, bu fikirlerin belirli bir
  birleşimi. Değeri deneyle gösterilmeli.
- "Güven alt sınırı ≥ %80" kapasite kuralı örneklem sayısına bağlı. Gerçek
  başarısı %90 olan bir model, n=20 testte bu kuralla yalnızca %12
  olasılıkla onaylanıyor. Bu yüzden kural, veriye uydurulan psikometrik eğriyle
  değiştirildi. [Deney kaydı (EXP-000)](EXPERIMENT_REGISTRY.md)
- L0–L9 merdiveni geri çekildi. Yerine çok eksenli kanıt sertifikaları geldi
  (RD-002).

Sınanan aralıklar, sonuçlar ve açık konular Türkçe özette yer alıyor. [Türkçe araştırma özeti](docs/tr/ARASTIRMA_OZETI.md)

## Araştırma önizlemesinin kapsamı

Araştırma önizlemesi üç sınanmış aralıkta referans ajanların başarı
sınırlarını raporlar. HRD’de kural sayısı, ISA’da sertifikalı optimum program
uzunluğu, xfer’da gizli durum sayısı değişir. Sabit parametreler ve sınanan
bütçeler protokol ekinde yer alır. [Önizleme kapsamı](protocols/ERRATA_v0.1.md#research-preview-scope)

## Pilot bulguları

- Referans ajanları, test edilen hrd ve ISA aralıklarında ve seçili xfer v2
  hücrelerinde rastgele tahminden ayrışıyor. Daha büyük xfer örnekleminde
  test edilen ardışık zorluk düzeylerinde başarı azaldı. [hrd (EXP-006b)](research/experiments/EXP-006b.md) · [ISA (EXP-013b)](research/experiments/EXP-013.md) · [xfer (EXP-019)](research/experiments/EXP-019.md) · [C4 tekrar deneyi (EXP-029)](research/experiments/EXP-029.md)
- ISA doğrulayıcısı, gösterilen örneklerle uyuşan ve karşı örneği bulunan tüm
  adayları reddetti. [EXP-022](research/experiments/EXP-022.md)
- Yerel modeller, test edilen hücrelerde çoğunlukla tabana yakın sonuç verdi.
  OpenRouter pilotu ağ erişimini bekliyor. [Yerel pilot (EXP-014)](research/experiments/EXP-014.md) · [OpenRouter pilotu (EXP-016)](research/experiments/EXP-016.md)

## Lisans

Kod Apache-2.0 lisanslı. Projenin kendi dokümantasyonu ve açık benchmark
verileri CC BY 4.0 lisanslı. [Lisans bildirimleri](NOTICE)

## Yazar

Kaan Doğan, bağımsız araştırmacı.
