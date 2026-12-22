# Ekip rehberi

Toplantı notlarının düzenlenmiş hali: kurulum, neyin nerede olduğu ve sunumda sorulabilecekler. Kararlar ve görevler için `docs/project_plan.md`.

## 1. Kurulum (bir kez)

1. GitHub Desktop ile repoyu klonla, sonra VS Code'da aç.
2. VS Code'da **Terminal > New Terminal** aç ve yaz:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

Python 3.11 veya üstü gerekir. Windows'ta ikinci satır `.venv\Scripts\activate` olur. Terminali her açtığında `activate` satırını yeniden çalıştır.

Her çalışmadan önce GitHub Desktop'ta **Fetch origin**, çıkarsa **Pull origin**'e bas.

## 2. Ne nerede?

| Aradığın | Yeri |
| --- | --- |
| Kelimeler ve zorlukları | `data/items.csv` (kaynak değerler: `data/items_norms.csv`) |
| Çalışma ve test günleri | `cogarch/sim/schedules.py` |
| Dört öğrenme kuralı | `cogarch/core/rules.py` |
| Modeller | `cogarch/models/actr`, `soar`, `clarion` |
| Parametre değerleri | Her modelin klasöründe `params.yaml` |
| Sonuç dosyaları | `results/<model>/<kural>/` |
| Grafikler | `figures/` (`plots` komutunu çalıştırınca oluşur) |
| Rapor taslakları | `report/` |
| Kaynakça | `report/07_references.md` |

Yeni bir modele başlarken `cogarch/models/dummy/` içindeki üç **dosyayı** (`__init__.py`, `model.py`, `params.yaml`) kendi modelinin klasörüne kopyala.

## 3. Çalıştırma

```bash
python -m cogarch.sim.runner --model clarion --rule R1 R2 R3 R4 --seeds 0-29
python -m cogarch.eval.metrics --models clarion --rule R1
python -m cogarch.eval.plots
```

Kural karşılaştırması `figures/rules_comparison.png` dosyasında: satırlar model, sütunlar kural. Her model kendi sonucunu ayrı klasöre yazar.

## 4. Test günleri

Beş test var, hepsi **son çalışmadan** sonra sayılır: 12 saat (sınav), 7, 14, 21 ve 28 gün. Toplantı notundaki "22. gün" ile 21 gün testi aynıdır, ayrı bir test yoktur.

## 5. Sunumda sorulabilir

**accuracy ile p_recall farkı nedir?**
`p_recall`, modelin bir kelimeyi hatırlama **olasılığıdır** (0-1). `accuracy`, gerçekten hatırlanan kelimelerin **oranıdır**. Hava durumu gibi: "yüzde 60 yağmur" `p_recall`, yağmurun gerçekten yağdığı günlerin oranı `accuracy`. İkisi birbirine yakın çıkar, fark şanstan gelir.
*p_recall is the predicted probability; accuracy is the share of words actually recalled.*

**Diğer terminal çıktıları ne?**

| Ad | Anlamı |
| --- | --- |
| `n` | Sanal öğrenci sayısı (30) |
| `ci95` | %95 güven aralığı, yani ortalamanın belirsizliği |
| `spacing_effect` | Spaced eksi massed. Artıysa spaced önde |
| `forgetting` | Sınav doğruluğu eksi 7 gün sonraki doğruluk |
| `latency_correct_s` | Doğru cevapların ortalama süresi (saniye) |

`spacing_effect` değerinin güven aralığı sıfırı içeriyorsa "fark var" demeyiz.

**Neden bu parametre değerleri?**
Herkes kendi `params.yaml` dosyasındaki her değerin anlamını ve kaynağını bilmeli. Makaleden gelmeyen değer için "bu bizim varsayımımız" denir.

**Neden ACT-R, Soar ya da CLARION yazılımı yerine saf Python?**
Üç modelin aynı takvimi, aynı kelimeleri ve aynı kuralları kullanması gerekiyordu. Mimarilerin tamamı yerine soruyu ilgilendiren bellek mekanizmalarını kendimiz yazdık. Sınırlılığı: Bunlar resmi yazılımlar değil, mekanizmaların sadeleştirilmiş uyarlamalarıdır.
*We reimplemented only the memory mechanisms, so all three models share the same task and rules. They are simplified adaptations, not the official software.*

**Grafikler nasıl okunur?**
Yatay eksen son çalışmadan sonra geçen süre, dikey eksen doğruluk. Kırmızı massed, mavi spaced. Dikey çubuklar belirsizliktir. Aradaki farkın güvenilir olup olmadığına `spacing_effect.png` ile bakılır.
