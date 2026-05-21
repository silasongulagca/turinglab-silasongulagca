# TuringLab - Sıla Songül AĞCA
Hesaplama Kuramı Final Ödevi

# Sıla Songül Ağca - Selçuk Üniversitesi Bilgisayar Mühendisliği
# TuringLab Proje Teknik Raporu (REPORT.md)

---

## 1. Giriş
TuringLab projesi, Hesaplama Kuramı dersi kapsamında, biçimsel matematiksel bir model olan Deterministic Single-Tape Turing Makinesinin (TM) nesneye yönelik programlama prensipleriyle simüle edilmesi amacıyla geliştirilmiştir. Proje, soyut otomat teorisi kurallarını çalışan ve test edilebilir somut bir yazılım mimarisine dönüştürmektedir. Bu kapsamda, YAML tabanlı biçimsel tanımları okuyabilen bir Turing motoru inşa edilmiş ve bu motor üzerinde koşturulmak üzere dört farklı algoritma tasarlanmıştır.

---

## 2. Mimari ve Tasarım Kararları
Projenin temel motor mimarisi `turinglab/tm_engine.py` paketi altında modüler olarak kurgulanmıştır. Sistem üç ana veri yapısı ve sınıftan oluşmaktadır:

* **`Tape` Sınıfı:** El kitabında belirtilen "Sıkça Yapılan Hatalar" uyarısı dikkate alınarak, şerit yapısı değiştirilemez (immutable) bir `str` yerine dinamik olarak genişleyebilen bir `list[str]` veri modeliyle tasarlanmıştır. Bu sayede her yazma işleminde bellekte yeni bir string nesnesi oluşturulmasının önüne geçilmiş ve zaman karmaşıklığı optimize edilmiştir. Kafa konumu negatif indekse düştüğünde (sola taşma) sistemin çökmemesi için güvenli sınır mekanizması kurulmuştur.
* **`SingleTapeTM` Sınıfı:** YAML dosyalarını `PyYAML` kütüphanesiyle parse eden ve durum geçiş matrisini `(mevcut_durum, okunan_karakter)` anahtarlarıyla bir Python sözlüğünde (`dict`) tutan ana yürütücü sınıftır. Bu sayede geçiş kurallarına $O(1)$ zaman karmaşıklığında erişim sağlanmaktadır.
* **`RunResult` ve `TapeConfiguration` Sınıfları:** Simülasyonun her adımındaki şerit durumunu, kafa pozisyonunu ve anlık durum geçmişini (`history`) saklayan hafif veri sınıflarıdır (dataclasses).

---

## 3. Tasarlanan TM'ler ve Hata Ayıklama Hikayeleri

### TM-1: Unary → Binary Çevirici (`unary_to_binary.yaml`)
* **Strateji:** Şeritteki unary (tekli) `1` dizilimini tarar. Her döngüde unary alanından bir adet `1` eksilterek bunu `X` ile işaretler ve şeridin sağ tarafında oluşturulan ikili (binary) sayı alanına matematiksel olarak bit düzeyinde 1 ekler.
* **Hata Ayıklama Hikayesi (Debugging Story):** Girdi olarak `111` (3) verildiğinde, simülatörün Adım 26'da `q_carry` durumundayken şeritte `0` okuduğu sırada `no_transition` hatasıyla durduğu gözlemlenmiştir. Yapılan incelemede, YAML dosyasındaki geçiş kurallarının girinti (indentation) yapısında küçük bir kayma olduğu ve motorun bu kuralı sözlüğe ekleyemediği tespit edilmiştir. YAML formatı düzeltilerek kural motor tarafından okunabilir hale getirilmiş ve makinenin başarıyla `accept` durumuna ulaşması sağlanmıştır.

## 3. Tasarlanan TM'ler ve Hata Ayıklama Hikayeleri (Devamı)

### TM-2: İki İkili Sayıyı Karşılaştıran TM (`binary_compare.yaml`)
* [cite_start]**Strateji:** $Sayı1\#Sayı2$ formatındaki girdide en anlamlı bitten (en soldan) başlayarak karşılıklı karakter eşleştirmesi yapar[cite: 184]. Soldaki taranmamış ilk bit ($0$ veya $1$) işaretlenerek saklanır (`X`), ardından sağ taraftaki karşılığı aranır. Eğer soldaki bit sağdakinden büyükse veya sağ taraf daha erken biterse makine kabul durumuna geçiş yapar.
* **Durum Sayısı ve Alfabe Seçimi:** Toplam 8 durum kullanılmıştır. Şerit alfabesi olarak girdiler haricinde işaretleme amacıyla `X` ve `Y` sembolleri tercih edilmiştir.
* [cite_start]**Karmaşıklık Analizi:** Girdi uzunluğu $n$ olmak üzere, kafanın iki sayı arasında sürekli git-gel yapmasından dolayı zaman karmaşıklığı en kötü durumda (worst-case) $O(n^2)$'dir[cite: 198].
* **Hata Ayıklama Hikayesi:** İlk tasarımlarda eşitlik ($Sayı1 = Sayı2$) durumunda makinenin sonsuz döngüye girdiği fark edilmiştir. Geçiş kurallarına karakter kalmadığında tetiklenecek bir ret (`q_reject`) kuralı eklenerek bu durum başarıyla çözülmüştür.

### TM-3: Dizgi Kopyalayıcı (`string_copy.yaml`)
* [cite_start]**Strateji:** Şeritte verilen $w$ dizgisini okur, her karakteri geçici olarak büyük harfe (`A` veya `B'`) dönüştürerek konum takibi yapar ve kelimenin aynısını şeridin sonuna, yerleştirilen bir $\#$ işaretinin ardına kopyalayarak $w\#w$ formuna getirir[cite: 187, 189, 190].
* **Durum Sayısı ve Alfabe Seçimi:** Modülerliği korumak adına 7 durum kullanılmıştır. [cite_start]Alfabede orijinal küçük harfler ile işaretleyici büyük harfler (`A`, `B'`) ayrıştırılmıştır[cite: 190].
* **Karmaşıklık Analizi:** Her karakterin kelimenin sonuna taşınması her adımda şerit boyu kadar yürümeyi gerektirdiğinden zaman karmaşıklığı $O(n^2)$ düzeyindedir.
* **Hata Ayıklama Hikayesi:** İlk kopyalanan karakterden sonra araya konulması gereken $\#$ sembolünün her döngüde mükerrer şekilde yeniden yazıldığı fark edilmiştir. Araya konulan ayracın durum kontrolü `q_copy_a` ve `q_copy_b` durumları içindeki boşluk (`B`) kontrolleriyle tek seferlik hale getirilmiştir.

### TM-4: Parantez Denge Kontrolü (`student_choice.yaml`)
* [cite_start]**Strateji:** Öğrenci seçimi olarak (c) şıkkındaki matematiksel parantez denge kontrolü seçilmiştir[cite: 191, 195]. Algoritma şeritteki ilk kapama parantezini `)` bulana kadar sağa ilerler, bulduğunda onu `X` ile işaretleyip hemen sola dönerek en yakın açma parantezini `(` arar ve onu da siler.
* **Durum Sayısı ve Alfabe Seçimi:** Karar mekanizmalarını yönetmek için 6 durum ve silme sembolü olarak `X` yardımcı karakteri kullanılmıştır.
* **Karmaşıklık Analizi:** İç içe parantezlerin elenmesi sürecinde şerit üzerinde yapılan taramalar nedeniyle zaman karmaşıklığı $O(n^2)$'dir.
* **Hata Ayıklama Hikayesi:** `(()` gibi dengesiz ve eksik kapatılmış parantez girdilerinde şeritte parantez kalmadığında motorun kabul durumuna geçtiği görülmüştür. Son aşamaya `q_check_clean` adında bir temizlik kontrol durumu eklenerek şeritte hiç silinmemiş `(` kalıp kalmadığı doğrulanmış ve hatalı kabuller engellenmiştir.

---

## 4. Kavramsal Tartışma: Halting Problemi ve TuringLab
[cite_start]El kitabında sunulan teorik sorulardan (a) seçeneği odaklı olarak [cite: 290, 291][cite_start]: **"Halting problemini TuringLab simülatörü içinde kesin olarak çözmek matematiksel olarak mümkün değildir."** [cite: 291]

Halting Problemi, Alan Turing tarafından kanıtlandığı üzere, genel bir algoritma kullanarak bir Turing makinesinin belirli bir girdiyle sonsuza kadar çalışıp çalışmayacağını (durup durmayacağını) önceden tahmin etmenin imkansız olduğunu söyler. Geliştirdiğimiz TuringLab motoru, deterministik adımları birebir simüle eden somut bir yürütücüdür. [cite_start]Motorun içerisindeki `max_steps` (örneğin 1000 adım) parametresi bir "çözüm" değil, sadece pratik bir kaynak sınırlandırmasıdır (timeout)[cite: 118, 131]. 

[cite_start]Eğer bir TM sonsuz döngüye giriyorsa, `max_steps` sınırına ulaşıldığında motorumuz `accepted=False` ve `reason="timeout"` döndürür[cite: 118]. Ancak bu durum makinenin "durduğunu ve reddettiğini" değil, sadece bizim sabrımızın/zamanımızın tükendiğini gösterir. Sınırı 10.000 yapsak dahi, makinenin 10.001. adımda durup durmayacağını simülatörün kendisi asla önceden kestiremez. Dolayısıyla, TuringLab teorik karar verilemezlik sınırlarını aşamaz.

---

## 5. Sınırlar ve İleri Çalışma
[cite_start]Mevcut TuringLab simülatörü yalnızca deterministik tek-şeritli Turing makinelerini kararlı bir şekilde çalıştırabilmektedir[cite: 16, 94]. [cite_start]Projeye bir hafta daha süre tanınması durumunda, el kitabında bonus olarak sunulan çok-şeritli simülasyon motoru (`multi_tape.py`) hayata geçirilerek karmaşıklık analizleri doğrulanabilir ve grafiksel çıktı üreten bir görselleştirici modül (`visualizer.py`) eklenebilirdi[cite: 20, 43, 51, 52].

---

## 6. Kaynakça
1. Sipser, M. (2012). *Introduction to the Theory of Computation* (3rd ed.). Cengage Learning.
2. Çetinkaya, A. (2026). [cite_start]*TuringLab Öğrenci El Kitabı*, Selçuk Üniversitesi Bilgisayar Mühendisliği Bölümü[cite: 2, 6].