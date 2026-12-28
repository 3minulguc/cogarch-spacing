# Proje planı: güncel hali

22 Aralık 2026. Bu belge eski PDF'in yerine geçer. Kodla çelişirse `CLAUDE.md` ve `cogarch/core/` geçerlidir.

**Yapay zekâ asistanına not:** Görev almadan önce bu dosyayı ve `CLAUDE.md`'yi oku. Sadece sana sorulan kişinin klasöründe çalış. Kuralları, takvimi ve test günlerini değiştirme. Sonucu güzelleştirmek için parametre ayarlama.

## 1. Bir bakışta proje

**Soru:** Toplam çalışma eşitken, kelimeleri son gece yığarak (massed) mı yoksa günlere yayarak (spaced) mı çalışmak daha kalıcıdır? ACT-R, Soar ve CLARION bu farkı hangi mekanizmayla açıklar?

Hoca konuyu beğendi ve üç değişiklik istedi:

| Hocanın isteği | Kararımız | Durum |
| --- | --- | --- |
| Veri seti bir kaynağa dayansın | 40 kelime yayınlanmış iki makaleden, kuralla seçildi | Main'de (PR #6) |
| Daha uzun süre karşılaştırılsın | Beş test: ertesi sabah, 7, 14, 21 ve 28 gün sonra | Kod hazır, PR açılacak |
| Birkaç farklı kural karşılaştırılsın | Dört ortak öğrenme kuralı: R1, R2, R3, R4 | Kod hazır, PR açılacak |

Hoca ayrıca kodu ve parametreleri sordu. Bu yüzden herkes kendi modelinin parametrelerini ve neden o değerleri seçtiğini anlatabilmeli (bölüm 7).

## 2. Deney

| | |
| --- | --- |
| Öğrenci | 30 sanal öğrenci (seed 0-29); aynı seed iki koşulda da aynı öğrenci |
| Malzeme | 40 İngilizce-Türkçe kelime, zorluk 0-1 (`data/items.csv`) |
| Massed | 8 tekrarın hepsi 6. gün akşamı |
| Spaced | 0, 2, 4 ve 6. günlerde ikişer tekrar |
| Testler | Son çalışmadan 12 saat, 7, 14, 21 ve 28 gün sonra |
| Ölçülen | Doğruluk, hatırlama olasılığı (`p_recall`), cevap süresi |
| Toplam | 3 model x 4 kural x 2 koşul x 30 öğrenci |

Zorluk, kelimenin iki dilde kaç yaşında öğrenildiğinin ortalamasıdır (Göz ve ark., 2017; Kuperman ve ark., 2012). Makaleler zorluğu doğrudan ölçmez, bu bizim göstergemizdir.

## 3. Dört öğrenme kuralı

Hepsi aynı soruya cevap verir: **Bir tekrar belleği ne kadar güçlendirir?** Cevap 0 ile 1 arasında bir ağırlıktır (`weight`).

| Kural | Ağırlık | Günlük dille | İlgili açıklama |
| --- | --- | --- | --- |
| **R1** every repetition | Hep 1 | Her tekrar sayılır | Karşılaştırma tabanı |
| **R2** once per session | Oturumdaki ilk tekrar 1, sonrakiler 0 | Aynı akşamki 8 tekrar bir kez sayılır | Farklı oturumlar farklı kanıttır |
| **R3** effort | 1 - `p_recall` | Unutmaya ne kadar yakınsan o kadar çok öğrenirsin | Deficient processing |
| **R4** successful recall | Cevabı görmeden hatırladıysan 1, yoksa 0 | Sadece başarılı hatırlama öğretir | Study-phase retrieval |

- Kelimenin ilk görülüşü her kuralda 1 sayılır.
- Kurallar bizim basitleştirmemizdir. Son sütundaki bağlantılar için kaynak bulunacak (Emin).
- Dört kuralın son hali, bu sürümle çalıştırılmadan önce sabitlendi. Dürüstlük notu: CLARION'ın ilk denemelerinde R1, R2 ve R3'e benzeyen sürümler görülmüştü; ACT-R'da hiçbiri denenmemişti. Bundan sonra sonuç beğenilmezse kural değiştirilmez, olduğu gibi raporlanır.

**Örnek:** Spaced öğrenci bir kelimeyi iki günde ikişer kez görüyor, hatırlama olasılığı her seferinde 0.8 olsun. Ağırlıklar R1'de 1, 1, 1, 1; R2'de 1, 0, 1, 0; R3'te 1, 0.2, 0.2, 0.2 olur.

## 4. Üç modelde de aynı olacak kararlar

- **Oturum:** Art arda iki kart arasında 30 dakikadan uzun boşluk varsa yeni oturum başlar. Ölçü, aynı kelimenin iki tekrarı değil, **herhangi iki kart** arasındaki süredir.
- **Test öğretmez:** Testte hatırlamak belleği güçlendirmez. Yoksa 7. gündeki test 14. gündeki sonucu değiştirir.
- **Ana sonuç R1'dir.** R2, R3 ve R4 onunla karşılaştırılır.
- **Parametreler dört kuralda da aynı kalır.** Kural başına ayrı ayar yapılmaz.

## 5. Kod sözleşmesi

Kurallar `cogarch/core/rules.py` içinde bir kez yazıldı. Hiçbir model kuralı kendisi yeniden yazmaz:

```python
from cogarch.core import LearningRule

# reset() içinde
self.rule = LearningRule(params["rule"], seed)

# study() içinde, öğrenmeden ÖNCE, her çalışma olayında tam bir kez
outcome = self.rule.study(item.item_id, t, p_recall)
outcome.weight     # 0..1, modelin öğrenmesi bununla çarpılır
outcome.recalled   # cevabı görmeden hatırladı mı
```

| Model | Ağırlık nereye uygulanır? |
| --- | --- |
| ACT-R | Yeni iz ağırlıkla eklenir: activation = ln(toplam w * yaş^-d). w = 0 ise iz eklenmez. |
| CLARION | Alt katta hızlı ve yavaş izin artışı w ile çarpılır. Üst katta chunk, hatırlandıysa w ağırlığıyla güçlenir. |
| Soar | Semantic memory güçlenmesi w ile çarpılır (ACT-R'daki gibi). w = 0 ise yeni epizot ve chunk oluşmaz. Cavit onaylayacak. |

Çalıştırma:

```bash
python -m cogarch.sim.runner --model <model> --rule R1 R2 R3 R4 --seeds 0-29
python -m cogarch.eval.metrics --models <model> --rule R1
python -m cogarch.eval.plots
```

Sonuçlar `results/<model>/<kural>/` altına yazılır. Eski düzendeki CSV'ler (`results/<model>/*.csv`) silinmeli.

## 6. Kim ne yapacak?

PR'ları Emin kontrol edip onaylar. Sıra önemli:

1. **Emin:** PR #5 ve #4'ü birleştirir, sonra ortak kurallar PR'ını açıp birleştirir.
2. **Herkes:** Main'i kendi branch'ine çeker.
3. **Model sahipleri** aşağıdaki işlerini yapıp PR açar.

| Kişi | İş |
| --- | --- |
| **Emin** | CLARION'ı `LearningRule`'a geçirmek, test ve CoALA dosyası, kaynakları doğrulamak, R2-R4 için kaynak bulmak |
| **Yiğit** | PR #3'ü güncellemek: `LearningRule`, `test_is_practice: false`, yeni kelimelerle dört kuralın sonuçları, dokümandaki sayılar ve "reluctant" örneği |
| **Cavit** | Soar modelinin ilk sürümünü doğrudan yeni kelimeler ve `LearningRule` ile yazmak. En öncelikli iş, çünkü GitHub'da henüz Soar kodu yok. |
| **Kerem** | Rapordaki yöntem bölümünü beş test ve dört kurala göre güncellemek, 14, 21 ve 28 gün için ölçümleri gözden geçirmek, bölümleri birleştirmek |

**PR kontrol listesi:** `pytest` geçiyor, sadece kendi klasörü değişmiş, dört kuralın sonucu var, her parametrenin kaynağı ya da "assumption" notu yazılı.

## 7. Parametreler: herkes kendi modelininkini bilmeli

Her model sahibi kendi tablosundaki her değerin ne işe yaradığını ve nereden geldiğini hocaya anlatabilmeli.

**CLARION (Emin).** Hiçbiri makaleden alınmadı, hepsi bizim varsayımımız.

| Parametre | Değer | Anlamı | Neden bu değer? |
| --- | --- | --- | --- |
| `a_fast`, `a_slow` | 0.5, 0.15 | Hızlı ve yavaş izin öğrenme hızı | Hızlı iz çabuk, yavaş iz az öğrensin |
| `tau_fast_h`, `tau_slow_h` | 24, 240 saat | İzlerin sönme süresi | Biri yaklaşık bir gün, diğeri on gün sürsün |
| `decay_d` | 0.5 | Açık bilginin unutulma hızı | Yaygın kullanılan değer, kaynağı doğrulanacak |
| `theta`, `s` | -1.5, 0.5 | Açık bilginin erişim eşiği ve keskinliği | Varsayım |
| `beta` | 0.5 | Üst katın ağırlığı | İki kat eşit olsun |

**ACT-R (Yiğit).** Temel değerler Pavlik ve Anderson (2003), Tablo 1'den (Yiğit'in PR #3'teki notuna göre).

| Parametre | Değer | Anlamı |
| --- | --- | --- |
| `decay_intercept`, `decay_scale` | 0.167, 0.232 | Unutma hızı. Bellek tazeyken tekrar edilen kelime daha hızlı unutulur. |
| `between_session_scale` | 0.031 | Oturumlar arasında zaman daha yavaş işler |
| `threshold`, `noise_s` | -0.669, 0.252 | Hatırlama eşiği ve rastgelelik |
| `latency_factor_s`, `fixed_time_s` | 1.0, 0.5 | Cevap süresi. Varsayım |
| `difficulty_weight` | 0.5 | Zor kelimenin eşiği yükseltmesi. Varsayım |

**Soar (Cavit).** Model yazılınca aynı biçimde eklenecek: değer, anlam, neden.

## 8. İlk deneme sonuçları

CLARION ve ACT-R dört kurala deneme olarak uyarlanıp çalıştırıldı. **Bunlar nihai değil**, model sahipleri kendi kodlarıyla yeniden üretecek. Tablo, son çalışmadan 7 gün sonraki doğruluğu gösterir.

| Kural | ACT-R massed | ACT-R spaced | CLARION massed | CLARION spaced |
| --- | --- | --- | --- | --- |
| R1 | 0.55 | **0.59** | **0.41** | 0.29 |
| R2 | 0.04 | **0.37** | 0.04 | **0.10** |
| R3 | 0.33 | **0.41** | 0.12 | **0.17** |
| R4 | **0.23** | 0.16 | **0.37** | 0.13 |

- **ACT-R aralık etkisini R1'de de gösteriyor.** Etki modelin kendi unutma mekanizmasından geliyor.
- **CLARION R1'de göstermiyor.** R2 ya da R3 gibi ek bir varsayıma ihtiyacı var.
- **R4 iki modelde de massed'i öne geçiriyor.** İki gün sonra hatırlanamayan kelime hiçbir şey öğretmediği için.
- **R2'ye dikkat:** Massed'de 1, spaced'de 4 tekrar sayılıyor. Spaced'in kazanması büyük ölçüde kuralın kendisinden gelir, güçlü kanıt değildir.
- **7. günden 28. güne kadar** kazanan taraf hiçbir kuralda değişmiyor. CLARION'da R2 ve R3'te 28. günde iki koşul da neredeyse sıfır, fark çok küçük.

## 9. Hoca sorarsa

- **Neden bu kurallar?** Her biri "bir tekrar ne öğretir?" sorusuna farklı bir cevap. Böylece sonucun mimariden mi, kuraldan mı geldiğini ayırabiliyoruz.
- **Bu insan verisi mi?** Hayır. Kelimeler yayınlanmış kaynaklardan, sonuçlar simülasyondan.
- **Modelin aralık etkisini göstermemesi başarısızlık mı?** Hayır. O modelin hangi varsayıma ihtiyaç duyduğunu gösterir.

## 10. Teslim

Son teslim: **14 Ocak 2027, 09:00.** Sunum 7-8 dakika, rapor kaynaklar dahil en fazla 20 sayfa.
