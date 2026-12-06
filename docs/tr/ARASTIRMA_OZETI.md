# DOGAN — Araştırma Özeti (Türkçe)

*Dynamic Open-ended General Ability Navigator: İnsandan Bağımsız Makine Zekâsı
Değerlendirmesi.* DOGAN bir araştırma prototipi. Deney bulguları ve test
koşulları kayda alındı. [Deney kayıtları](../../EXPERIMENT_REGISTRY.md)

## Amaç

Yapay zekâ sistemlerinin kapasitesini, insan performansını ölçek, normalleştirme
veya tavan olarak kullanmadan ölçmek. Bunun için çözücüyle sertifikalanmış,
üretilmiş etkileşimli ortamlar kullanılıyor. Her puan, beyan edilmiş görev
ailelerine göredir. Bedava öğle yemeği yoktur (No Free Lunch), bu yüzden
"evrensel zekâ" iddiası da yoktur.

## Ölçüm

- **Sınır kestiricisi.** Her aile için zorluk, üreticinin bildiği kesin
  parametrelerle tanımlanır. Kapasite sınırı, veriye uydurulan başarı eğrisinin
  varsayılan %80 eşiğini kestiği zorluk düzeyidir.
- **Örneklem büyüklüğü.** Yönergedeki “güven alt sınırı ≥ %80” kuralında
  aynı başarı olasılığına sahip bir sistemin onay şansı test sayısıyla
  değişir. [EXP-000](../../EXPERIMENT_REGISTRY.md) · [SIM-001](../../research/experiments/SIM-001.md)
- **Güven aralığı.** Profil olabilirlik yönteminin kapsaması, sınanan
  simülasyon koşullarında %94,7–96,0 aralığındaydı. [SIM-003](../../research/experiments/SIM-003.md)
- **Kontrol modeli.** "Adım başına güvenilirlik" sıfır modeli, zorluk
  özellikleri birbirinden bağımsız örneklenirse ayırt edilebiliyor
  (SIM-002).

## Ortam aileleri

| Aile | Görev | Önizlemede sınanan aralık |
|---|---|---|
| `hrd` v1 | Deney yaparak gizli kuralları keşfetmek | R = 1–5, A = 4, V = 3, D = 1, bütçe 8 |
| `isa` v4 | Komut kümesini öğrenip iki hedef için program yazmak | O = 2–5, K = N = 3, bütçe 24 ve 48. O = 2 ve 3 alıştırma düzeyleri |
| `xfer` v2 | Gizli durum makinesini öğrenip sorguları yanıtlamak | S = 3–5, A = 2, Dd = 1, bütçe 16 ve 32 |

Bu üç aralık referans ajan deneylerine dayanıyor. Üreticilerin diğer
parametreleri keşif amaçlı deneylerde kullanılabilir. `hrd-set` için ayrıca
üretici farklılığı sınandı. [Kapsam](../../protocols/ERRATA_v0.1.md#research-preview-scope) · [EXP-028](../../research/experiments/EXP-028.md)

## Bulgular

1. **Yapısal zorluk.** ISA’da referans başarısı, sertifikalı en kısa program
   uzadıkça test edilen aralıkta düştü. HRD’de kural zinciri derinliği için
   tutarlı bir zorluk sırası doğrulanmadı. [EXP-013b](../../research/experiments/EXP-013.md) · [EXP-035](../../research/experiments/EXP-035.md)
2. **Transfer.** `xfer` v1 referans ajanlarında aynı yapıdan gelen
   deneyim, plaseboya göre 0,575–0,90 arasında başarı artışı sağladı.
   Yanlış ön bilgi bazı bütçelerde başarıyı düşürdü. [EXP-009](../../research/experiments/EXP-009.md)
3. **Yerel model pilotları.** İki topluluk uyarlaması, sınanan ISA hücresinde
   ayrı ayrı 0/10, xfer hücresinde ayrı ayrı 1/10 başarı gösterdi. Örneklem
   küçük olduğu için güven aralıkları geniş. Sonuçlar kullanılan uyarlama,
   istem sürümü ve bütçeyle birlikte okunmalı. [EXP-034](../../research/experiments/EXP-034.md)

## Açık konular

- **Dış geçerlilik (H7).** Sınırların görülmemiş görevlerde başarıyı ne
  ölçüde öngördüğü ve ADeLe ile karşılaştırma açık.
- **Model pilotları.** OpenRouter pilotu ağ erişimini bekliyor. H2 model
  çalışması ertelendi. [EXP-016](../../research/experiments/EXP-016.md) · [EXP-027](../../research/experiments/EXP-027.md)
- **Daha geniş kapsam.** HRD zincir derinliği ve ISA kayıt sayısı gibi
  parametrelerin zorlukla ilişkisi araştırılmaya devam ediyor. [M05 raporu](../milestones/M05_REPORT.md)

## Yayın duyurusu taslağı

DOGAN, yapay zekâ sistemlerini üretilmiş etkileşimli görevlerde değerlendirmek
için geliştirilmiş bir araştırma prototipidir. İlk önizleme, referans
ajanlarla sınanmış üç aralığı kapsıyor: HRD’de kural sayısı, ISA’da sertifikalı
en kısa program uzunluğu ve xfer’da gizli durum sayısı. Deney kayıtları
üretici sürümlerini, etkileşim bütçelerini ve değerlendirme sonuçlarını içeriyor.
Kaynak kodu, deney verileri ve yeniden üretim betikleri incelemeye hazır.
