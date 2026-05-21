# TuringLab - Sıla Songül AĞCA
Otomata Teorisi ve Biçimsel Diller Final Ödevi

## 🎥 PROJE SUNUM VİDEOSU
> 🔗 **[Sunum Videosunu İzlemek İçin Buraya Tıklayın](BURAYA_YOUTUBE_LINKINI_YAPISTIR_SILA)**
> *(Not: Projenin canlı demosu, otomatik testlerin koşturulması ve mimari detaylar video içerisinde sesli olarak analiz edilmiştir.)*

---

## 📁 Proje Klasör Yapısı
```text
turinglab-silasongulagca/
│
├── machines/                  # Tasarlanan Turing Makinesi Kuralları (YAML)
│   ├── binary_compare.yaml
│   ├── parentheses_balance.yaml
│   ├── string_copy.yaml
│   └── unary_to_binary.yaml
│
├── tests/                     # Otomatik Birim Testleri
│   └── test_tm_engine.py
│
├── turinglab/                 # Turing Makinesi Çekirdek Motoru
│   ├── __init__.py
│   └── tm_engine.py
│
├── deneme.py                  # Canlı Simülasyon Çalıştırma Betiği
├── README.md                  # Teknik Rapor ve Proje Dokümantasyonu
└── requirements.txt           # Bağımlılık Listesi (PyYAML, pytest)

1. Giriş
TuringLab projesi, Otomata Teorisi ve Biçimsel Diller dersi kapsamında, biçimsel matematiksel bir model olan Deterministic Single-Tape Turing Makinesinin (TM) nesneye yönelik programlama prensipleriyle simüle edilmesi amacıyla geliştirilmiştir. Proje, soyut otomat teorisi kurallarını çalışan ve test edilebilir somut bir yazılım mimarisine dönüştürmektedir. Bu kapsamda, YAML tabanlı biçimsel tanımları okuyabilen bir Turing motoru inşa edilmiş ve bu motor üzerinde koşturulmak üzere dört farklı algoritma tasarlanmıştır.

2. Mimari ve Tasarım Kararları
Projenin temel motor mimarisi turinglab/tm_engine.py paketi altında modüler olarak kurgulanmıştır. Sistem üç ana veri yapısı ve sınıftan oluşmaktadır:Tape Sınıfı: El kitabında belirtilen "Sıkça Yapılan Hatalar" uyarısı dikkate alınarak, şerit yapısı değiştirilemez (immutable) bir str yerine dinamik olarak genişleyebilen bir list[str] veri modeliyle tasarlanmıştır. Bu sayede her yazma işleminde bellekte yeni bir string nesnesi oluşturulmasının önüne geçilmiş ve zaman karmaşıklığı optimize edilmiştir. Kafa konumu negatif indekse düştüğünde (sola taşma) sistemin çökmemesi için güvenli sınır mekanizması kurulmuştur.SingleTapeTM Sınıfı: YAML dosyalarını PyYAML kütüphanesiyle parse eden ve durum geçiş matrisini (mevcut_durum, okunan_karakter) anahtarlarıyla bir Python sözlüğünde (dict) tutan ana yürütücü sınıftır. Bu sayede geçiş kurallarına O(1) zaman karmaşıklığında erişim sağlanmaktadır.RunResult ve TapeConfiguration Sınıfları: Simülasyonun her adımındaki şerit durumunu, kafa pozisyonunu ve anlık durum geçmişini (history) saklayan hafif veri sınıflarıdır (dataclasses).

3. Tasarlanan TM'ler ve Hata Ayıklama Hikayeleri
TM-1: Unary → Binary Çevirici (unary_to_binary.yaml)
Strateji: Şeritteki unary (tekli) 1 dizilimini tarar. Her döngüde unary alanından bir adet 1 eksilterek bunu X ile işaretler ve şeridin sağ tarafında oluşturulan ikili (binary) sayı alanına matematiksel olarak bit düzeyinde 1 ekler.
Hata Ayıklama Hikayesi (Debugging Story): Girdi olarak 111 (3) verildiğinde, simülatörün Adım 26'da q_carry durumundayken şeritte 0 okuduğu sırada no_transition hatasıyla durduğu gözlemlenmiştir. Yapılan incelemede, YAML dosyasındaki geçiş kurallarının girinti (indentation) yapısında küçük bir kayma olduğu ve motorun bu kuralı sözlüğe ekleyemediği tespit edilmiştir. YAML formatı düzeltilerek kural motor tarafından okunabilir hale getirilmiş ve makinenin başarıyla accept durumuna ulaşması sağlanmıştır.

TM-2: İki İkili Sayıyı Karşılaştıran TM (binary_compare.yaml)
Strateji: Sayı1#Sayı2 formatındaki girdide en anlamlı bitten (en soldan) başlayarak karşılıklı karakter eşleştirmesi yapar. Soldaki taranmamış ilk bit (0 veya 1) işaretlenerek saklanır (X), ardından sağ taraftaki karşılığı aranır. Eğer soldaki bit sağdakinden büyükse veya sağ taraf daha erken biterse makine kabul durumuna geçiş yapar.Durum Sayısı ve Alfabe Seçimi: Toplam 8 durum kullanılmıştır. Şerit alfabesi olarak girdiler haricinde işaretleme amacıyla X ve Y sembolleri tercih edilmiştir.Karmaşıklık Analizi: Girdi uzunluğu $n$ olmak üzere, kafanın iki sayı arasında sürekli git-gel yapmasından dolayı zaman karmaşıklığı en kötü durumda (worst-case) $O(n^2)$'dir.Hata Ayıklama Hikayesi: İlk tasarımlarda eşitlik (Sayı1 = Sayı2) durumunda makinenin sonsuz döngüye girdiği fark edilmiştir. Geçiş kurallarına karakter kalmadığında tetiklenecek bir ret (q_reject) kuralı eklenerek bu durum başarıyla çözülmüştür.

TM-3: Dizgi Kopyalayıcı (string_copy.yaml)
Strateji: Şeritte verilen w dizgisini okur, her karakteri geçici olarak büyük harfe (A veya B) dönüştürerek konum takibi yapar ve kelimenin aynısını şeridin sonuna, yerleştirilen bir # işaretinin ardına kopyalayarak w#w formuna getirir.Durum Sayısı ve Alfabe Seçimi: Modülerliği korumak adına 7 durum kullanılmıştır. Alfabede orijinal küçük harfler ile işaretleyici büyük harfler (A, B) ayrıştırılmıştır.Karmaşıklık Analizi: Her karakterin kelimenin sonuna taşınması her adımda şerit boyu kadar yürümeyi gerektirdiğinden zaman karmaşıklığı $O(n^2)$ düzeyindedir.Hata Ayıklama Hikayesi: İlk kopyalanan karakterden sonra araya konulması gereken # sembolünün her döngüde mükerrer şekilde yeniden yazıldığı fark edilmiştir. Araya konulan ayracın durum kontrolü q_copy_a ve q_copy_b durumları içindeki boşluk (B) kontrolleriyle tek seferlik hale getirilmiştir.

TM-4: Parantez Denge Kontrolü - Öğrenci Seçimi (student_choice.yaml)
Strateji: Öğrenci seçimi olarak el kitabındaki (c) şıkkında yer alan matematiksel parantez denge kontrolü seçilmiş ve student_choice.yaml ismiyle kurgulanmıştır. Algoritma şeritteki ilk kapama parantezini ) bulana kadar sağa ilerler, bulduğunda onu X ile işaretleyip hemen sola dönerek en yakın açma parantezini ( arar ve onu da siler.Durum Sayısı ve Alfabe Seçimi: Karar mekanizmalarını yönetmek için 6 durum ve silme sembolü olarak X yardımcı karakteri kullanılmıştır.Karmaşıklık Analizi: İç içe parantezlerin elenmesi sürecinde şerit üzerinde yapılan taramalar nedeniyle zaman karmaşıklığı $O(n^2)$'dir.Hata Ayıklama Hikayesi: (() gibi dengesiz ve eksik kapatılmış parantez girdilerinde şeritte parantez kalmadığında motorun kabul durumuna geçtiği görülmüştür. Son aşamaya q_check_clean adında bir temizlik kontrol durumu eklenerek şeritte hiç silinmemiş ( kalıp kalmadığı doğrulanmış ve hatalı kabuller engellenmiştir.


4. Kavramsal Tartışma: Halting Problemi ve TuringLab
Halting Problemi, Alan Turing tarafından kanıtlandığı üzere, genel bir algoritma kullanarak bir Turing makinesinin belirli bir girdiyle sonsuza kadar çalışıp çalışmayacağını (durup durmayacağını) önceden tahmin etmenin imkansız olduğunu söyler. Geliştirdiğimiz TuringLab motoru, deterministik adımları birebir simüle eden somut bir yürütücüdür. Motorun içerisindeki max_steps (örneğin 1000 adım) parametresi bir "çözüm" değil, sadece pratik bir kaynak sınırlandırmasıdır (timeout).

Eğer bir TM sonsuz döngüye giriyorsa, max_steps sınırına ulaşıldığında motorumuz accepted=False ve reason="timeout" döndürür. Ancak bu durum makinenin "durduğunu ve reddettiğini" değil, sadece bizim zamanımızın tükendiğini gösterir. Sınırı 10.000 yaksak dahi, makinenin 10.001. adımda durup durmayacağını simülatörün kendisi asla önceden kestiremez. Dolayısıyla, TuringLab teorik karar verilemezlik sınırlarını aşamaz.


5. Sınırlar ve İleri Çalışma
Mevcut TuringLab simülatörü yalnızca deterministik tek-şeritli Turing makinelerini kararlı bir şekilde çalıştırabilmektedir. Projeye daha fazla süre tanınması durumunda, el kitabında bonus olarak sunulan çok-şeritli simülasyon motoru (multi_tape.py) hayata geçirilerek karmaşıklık analizleri doğrulanabilir ve grafiksel çıktı üreten bir görselleştirici modül (visualizer.py) eklenebilirdi.

6. Kaynakça
Sipser, M. (2012). Introduction to the Theory of Computation (3rd ed.). Cengage Learning.

Çetinkaya, A. (2026). TuringLab Öğrenci El Kitabı, Selçuk Üniversitesi Bilgisayar Mühendisliği Bölümü.