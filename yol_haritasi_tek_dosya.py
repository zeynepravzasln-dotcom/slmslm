"""Yapay Zekâ Yol Haritam — tek dosyalık Streamlit sürümü.

Bütün veriler (haftalar, sözler, sticker'lar) bu dosyanın içinde.
Çalıştırmak için önce bir kez:  pip install streamlit
Sonra bu dosyayı VS Code'da Run ile ya da terminalde  python <dosya_adı>.py  ile çalıştır;
uygulama tarayıcıda kendiliğinden açılır.

İlerlemen bu dosyanın yanındaki yol_haritasi_verilerim.json dosyasına kaydedilir.
"""

from __future__ import annotations

import base64
import json
import random
import uuid
from datetime import date, timedelta
from html import escape
from pathlib import Path

import streamlit as st

# "python dosya.py" ile çalıştırılırsa kendini "streamlit run" ile yeniden başlatır
if __name__ == "__main__" and not st.runtime.exists():
    import sys
    from streamlit.web import cli as _stcli
    sys.argv = ["streamlit", "run", __file__]
    sys.exit(_stcli.main())

# ---------------------------------------------------------------------------
# Dosyalar ve sabitler
# ---------------------------------------------------------------------------
PROGRAM_START = date(2026, 12, 7)
STATUSES = ["Başlamadı", "Devam ediyor", "Tamamlandı", "Ertelendi"]
PHASES = ["Ders", "Vize", "Final", "Tatil", "Bayram", "Yaz"]
PHASE_COLORS = {
    "Ders": ("#3b6fe0", "#e5edff"),
    "Vize": ("#d6731b", "#fdeedd"),
    "Final": ("#cf3d3d", "#fde4e4"),
    "Tatil": ("#23935f", "#dff4e9"),
    "Bayram": ("#8a49d1", "#f0e6fc"),
    "Yaz": ("#b58a00", "#fbf1cc"),
}
STATUS_COLORS = {
    "Başlamadı": "#9a7f8c",
    "Devam ediyor": "#2346d9",
    "Tamamlandı": "#1d8a55",
    "Ertelendi": "#c26a10",
}
RES_COLORS = {
    "Video": ("#cf3d3d", "#fde4e4"),
    "Kaynak": ("#3b6fe0", "#e5edff"),
    "İlham": ("#8a49d1", "#f0e6fc"),
    "Pratik": ("#23935f", "#dff4e9"),
    "Araç": ("#b58a00", "#fbf1cc"),
}
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
          "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


# ---------------------------------------------------------------------------
# Gömülü veriler: 280 günlük söz, sticker çizimleri, 40 haftanın başlangıç hâli
# ---------------------------------------------------------------------------
QUOTES = ['Bugün yazdığın tek satır kod, bir yıl sonraki seni inşa ediyor.',
 'Her büyük yolculuk tek bir "import" satırıyla başlar.',
 'İlk adım en zorudur. Sen onu atmak üzeresin.',
 "Bugün ilk commit'ini at. Tarih yazıyorsun.",
 'Python seni ısırmaz, sadece biraz girintiye takıntılı.',
 'Git, hatalarından korkmaman için var. Rahat ol, her şey geri alınabilir.',
 'Hata mesajı bir duvar değil, bir yol tabelası.',
 'Damlaya damlaya göl olur. Haftada 6 saat, yılda 300 saat eder.',
 'NumPy dizileri gibi ol: düzenli, hızlı ve şaşırtıcı derecede güçlü.',
 'Vektörleri toplar gibi günlerini topla. Sonuç sandığından büyük olacak.',
 'Bugün öğrendiğin bir indeksleme, yarın yazacağın bir modelin temeli.',
 'Yavaş gitmekten korkma, sadece durmaktan kork.',
 'Veri, hikâyesini sabırla soranlara anlatır.',
 "Pandas'ın groupby'ı gibi: dağınık günleri anlamlı haftalara dönüştür.",
 "SQL'de öğrendiğin her sorgu, Pandas'ta bir arkadaşla buluşuyor.",
 'Bir grafik bin satırlık tablodan daha çok şey söyler. Bugün bir tane çiz.',
 'Normal dağılımın ortasında olmak zorunda değilsin. Uçta parlamak da bir seçenek.',
 'İstatistik, belirsizliği anlamanın sanatı. Sen de onu öğreniyorsun.',
 'Final haftası da geçecek. Sen hep olduğu gibi kalacaksın: çalışkan.',
 'Sınavlar seni ölçmez, sadece o günü ölçer.',
 'Günde 15 dakika bile, sıfır dakikadan sonsuz kat fazladır.',
 'Dinlenmek de ilerlemenin bir parçası. Pil dolmadan sinyal güçlenmez.',
 'Bir sınav kâğıdı, bütün yolculuğunu anlatmaya yetmez.',
 'Bu hafta okulun önce. Yol haritası seni bekler, kaçmıyor.',
 'Notların ne olursa olsun, öğrenme isteğin en yüksek notun.',
 'Tatil, kendi projen için en güzel laboratuvar.',
 'İlgini çeken bir veri seç. Merak, en iyi yakıttır.',
 'Veri temizlemek sıkıcı gelebilir, ama her temiz satır bir zafer.',
 'Gerçek veri dağınıktır. Gerçek mühendis onu toparlayandır.',
 'Bir soru sor, veriye sor, cevabı grafiğe dök. Analiz bu kadar.',
 'İlk projen mükemmel olmak zorunda değil, bitmiş olmak zorunda.',
 'README yazmak, projene ses vermek demek.',
 'GitHub profilindeki her yeşil kare, verdiğin bir sözün kanıtı.',
 'Bir projeyi bitirmek, on projeye başlamaktan daha değerli.',
 'Lineer cebir korkutucu görünür, ta ki bir kez görselleştirene kadar.',
 'Matrisler sadece sayı kutuları değil, dünyayı dönüştüren makineler.',
 'Özdeğerler gibi ol: dönüşümler ne olursa olsun yönünü koru.',
 "CV'n bugün kısa olabilir. Bu yılın sonunda sayfaya sığmayacak.",
 'Kendini anlatmayı öğren. En iyi proje bile sunulmayı bekler.',
 'Makine öğrenmesine hoş geldin. Burası, merakın kod olduğu yer.',
 'Model de sen de aynı şekilde öğreniyorsunuz: hata yap, düzelt, tekrar dene.',
 'Her uzman bir zamanlar "fit" ile "predict"in farkını bilmiyordu.',
 'Staj başvurusu yapmak cesaret ister. Cesaret de bir beceridir.',
 'Bir "hayır" cevabı, bir "evet"e bir adım daha yakın olduğun anlamına gelir.',
 'Gradyan inişi gibi ilerle: küçük adımlar, hep doğru yöne.',
 'Kayıp fonksiyonu düşüyorsa doğru yoldasın. Senin de öyle.',
 'Sıfırdan yazdığın regresyon, kütüphaneyi kullanmaktan bin kat öğretici.',
 'Öğrenme hızını iyi ayarla: ne çok hızlı, ne çok yavaş.',
 'Bir eğriye çizgi çekmek basit görünür. Sen ise arkasındaki matematiği biliyorsun.',
 "Lojistik regresyon gibi kararlı ol: 0 ya da 1. Bugün 1'i seç.",
 'Sınıflandırma modelin gibi sen de her gün biraz daha az yanılıyorsun.',
 "Titanic'te herkes kurtulamadı, ama senin modelin denemeye değer.",
 "Overfitting'e düşme: tek bir kötü güne göre kendini değerlendirme.",
 'Test verisi gibi ol: kendini zorlayan sorulara açık.',
 'Precision mı, recall mı? Bugün ikisinden de yüksek olacaksın.',
 'Cross-validation gibi: kendini tek bir denemeyle yargılama.',
 'Karar ağacı gibi her soruyla netleş.',
 'Bir ağaç tek başına yanılabilir, orman birlikte güçlüdür. Destek istemekten çekinme.',
 'Bayramın mübarek olsun. Bugün tatlı ye, yarın tatlı kod yaz.',
 'Rastgele orman bile rastgele değil. Senin çalışman da tesadüf değil.',
 'Kümeler gibi: benzerlerini bul, birlikte büyü.',
 'PCA gibi: gürültüyü at, en önemli boyuta odaklan.',
 'Karmaşık görünen her şeyin altında birkaç temel bileşen vardır.',
 'Takıldığın yer, öğrenmenin tam olarak gerçekleştiği yer.',
 'Fikirler bedava, uygulamak paha biçilmez. Proje 2 başlıyor.',
 'Gerçek bir kullanıcının işine yarayan küçük bir proje, kimsenin kullanmadığı büyük projeden iyidir.',
 'Plan yapmak, geleceğe yazdığın bir mektuptur.',
 'Veri toplamak sabır ister. Sabrın meyvesi tatlıdır.',
 'Merak et, dene, kır, düzelt. Mühendislik budur.',
 'Vize haftası yaklaşıyor. Derin bir nefes al, sen hazırsın.',
 'Proje bekleyebilir, sınavın bekleyemez. Öncelik vermek de bir beceridir.',
 'Bir haftalık mola, yolculuğun bitmesi değil.',
 'Yorulduğunda dinlen, ama bırakma.',
 'Bir sınav sadece bir veri noktası. Trend çizgin yukarı bakıyor.',
 'Birden fazla model dene. Hayatta da tek bir yolda ısrar etme.',
 'En iyi model her zaman en karmaşık olan değildir.',
 'Modelini kaydet, emeğini kaydet, kendini kutla.',
 'Kodun bir arayüze kavuştuğunda, fikrin hayata kavuşur.',
 'Streamlit ile birkaç satır, insanlar için koca bir deneyim.',
 'Kullanıcının göremediği bir model, söylenmemiş bir söz gibidir.',
 'Yayına almak cesaret ister. Dünyaya "işte yaptım" demek bu.',
 'Bugün yayına aldığın uygulama, yarın görüşmede açacağın link.',
 "Hugging Face'teki o küçük uygulama, senin dijital imzan.",
 'Branch açmak, korkmadan denemek demektir.',
 'Pull request, işini başkalarıyla paylaşma cesaretidir.',
 'Paylaş! Yaptığın şeyi kimse bilmiyorsa, kimse sana kapı açamaz.',
 "LinkedIn'deki tek bir gönderi, bir stajın başlangıcı olabilir.",
 "Kaggle'da ilk sırada olmak zorunda değilsin. İlk gönderimi yapmak yeter.",
 "Leaderboard'da yerin değişir, ama öğrendiğin hep seninle kalır.",
 'İngilizce bir makale okumak, dünyanın kapısını aralamak demek.',
 'Bilmediğin her kelime, yarın kullandığın bir kelime.',
 'Kaynakların çoğu İngilizce, ama merak her dilde aynı.',
 'Dönem sonu yaklaşıyor. Bitiş çizgisini görmek güç verir.',
 'Kısa tekrarlar, uzun süreli hafıza.',
 'Finaller bitince güneş daha parlak doğacak.',
 'Sınav stresi geçicidir, kazandığın disiplin kalıcı.',
 'Uyumak da çalışmanın bir parçası. Beynin gece öğrendiklerini düzenler.',
 'Yaz geldi. Artık zaman senin, plan senin, proje senin.',
 'Gerçek bir problemi çözen proje, en güçlü CV satırıdır.',
 'Büyük düşün, küçük başla, hemen başla.',
 'Veriyi bir veritabanında tutmak, projeni büyümeye hazırlamak demek.',
 'Hiperparametre ayarı gibi: küçük değişiklikler, büyük farklar.',
 'Sabır acıdır, meyvesi tatlıdır. Bu yılın meyvesi portföyün olacak.',
 'Bir API yazdığında, modelin artık herkesle konuşabilir.',
 'FastAPI hızlı, sen de hızlanıyorsun.',
 "Docker'ın balinası gibi ol: her yerde aynı güçle çalış.",
 '"Benim bilgisayarımda çalışıyordu" devri bitti. Artık konteynerin var.',
 'Uçtan uca bir proje bitirdin mi? O zaman artık bir mühendissin.',
 "Kaggle'da başkalarının kodunu okumak, en iyi öğretmenlerden ders almak gibidir.",
 'Skorun yüzde bir arttı mı? Bu, yüzde bir daha iyi bir sen demek.',
 'Öğrendiklerini not al. Gelecekteki sen teşekkür edecek.',
 'Derin öğrenmeye hoş geldin. Burada her katman yeni bir anlam taşır.',
 'Bir nöron basittir. Milyonlarcası bir araya gelince sihir olur. Senin günlerin de öyle.',
 'Geri yayılım gibi: hatanı geriye doğru izle, her katmanda biraz düzelt.',
 'Aktivasyon fonksiyonun gibi: doğru girdiyle ateşlen.',
 "PyTorch'un alevi yandı. Şimdi onu büyütme zamanı.",
 'Tensörler sadece çok boyutlu diziler. Sen de çok boyutlu birisin.',
 "MNIST'teki el yazısı rakamları tanıyan model, senin el emeğinle doğdu.",
 "CNN'ler kenarları, sonra şekilleri, sonra nesneleri görür. Sen de adım adım büyüyorsun.",
 'Bir görüntüyü sınıflandıran model yazdın. Bir yıl önce bu hayal gibiydi.',
 'Portföyün, bu yılın hikâyesini senin yerine anlatacak.',
 'Güzel bir README, iyi bir ilk izlenimdir.',
 'Profilindeki her proje, harcadığın saatlerin vitrini.',
 '40 hafta önce Python tekrarı yapıyordun. Şimdi CNN eğitiyorsun. Bunu unutma.',
 'Yılı değerlendirirken kendine nazik ol. Çok yol kat ettin.',
 'Bir yolculuğun sonu, bir sonrakinin başlangıcıdır.',
 'Sen bir yapay zekâ mühendisi olmaya çalışmıyorsun; zaten oluyorsun.',
 'Mükemmel kodu bekleme. Çalışan kodu yaz, sonra güzelleştir.',
 'Her commit, gelecekteki işvereninin okuyacağı bir cümle.',
 'Kimse ilk denemesinde PyTorch bilmiyordu. Herkes bir "Hello World" ile başladı.',
 'Bugünkü sen, dünkü sene karşı yarışıyor. Başkasına değil.',
 'Yapay zekâ geleceği değiştiriyor; sen de onu yapanlardan birisin.',
 "Küçük bir ilerleme de ilerlemedir. Sticker'ını hak ediyorsun.",
 'Zor geliyorsa büyüyorsun demektir.',
 "README'ni yazarken gurur duyacağın projeler yap.",
 '40 hafta uzun görünür, ama her hafta sadece bir adım.',
 "Kahveni al, notebook'unu aç, 25 dakika. Gerisi kendiliğinden gelir.",
 'Bugün yapabileceğin en küçük şeyi yap. Yarın biraz daha büyüğünü.',
 'Motivasyon gelir gider, alışkanlık kalır.',
 'Kendine bugün bir saat ver. Gelecekteki sen bunu asla unutmayacak.',
 'Zihnin bir model gibi: ne kadar çok veri görürse o kadar iyi genelleştirir.',
 'Anlamadığın bir konuyu anlamaya çalışmak, onu bilmekten daha cesur bir iştir.',
 'Her bug, kodunun sana bir şey öğretme çabası.',
 "Stack Overflow'da arama yapmak hile değil, mühendisliğin ta kendisi.",
 'Bir problem üzerinde 20 dakika düşün, sonra yardım iste. İkisi de beceri.',
 'En iyi programcılar en çok hata yapanlardır, çünkü en çok deneyenlerdir.',
 'Kod yazmak yazı yazmak gibidir: önce taslak, sonra düzenleme.',
 'Okunabilir kod, gelecekteki kendine yazdığın bir nezaket.',
 'Değişken isimlerini güzel seç. Kodun da senin gibi anlaşılmayı hak ediyor.',
 'Bir fonksiyon bir iş yapar. Sen de bugün bir işe odaklan.',
 'Çok şey öğrenmek değil, öğrendiğini derinleştirmek önemli.',
 'Bilgi paylaştıkça çoğalır. Bugün bir arkadaşına bir şey anlat.',
 'Bugün anlamadığın şey, üç hafta sonra başkasına anlattığın şey olacak.',
 'Başarı, her gün tekrarlanan küçük çabaların toplamıdır.',
 'Düşmek ayıp değil, kalkmamak ayıp.',
 'Ağaç yaşken eğilir. Sen tam zamanında başladın.',
 'Bin kilometrelik yol bile tek bir adımla başlar.',
 'Bugün tohum ek, yazın meyvesini topla.',
 'Kendinle yarış. Kazanan hep sen olacaksın.',
 'Plan yapmayan, başarısız olmayı planlar. Senin bir planın var.',
 'Bugün kendine "yapabilir miyim?" diye değil, "nasıl yaparım?" diye sor.',
 'İmkânsız sadece henüz yapılmamış olandır.',
 'Her uzman bir zamanlar acemiydi.',
 'Yorgunluk geçer, gurur kalır.',
 'Yavaş ilerlemek de ilerlemektir. Kaplumbağa da yarışı bitirdi.',
 'Odaklan. Bildirimleri kapat, sekmeleri kapat, sadece sen ve kodun.',
 'Pomodoro tekniği: 25 dakika çalış, 5 dakika dinlen, tekrar et.',
 'Bugün bir şey öğrendiysen, bugün boşa geçmedi.',
 'Merak ettiğin bir şeyi araştır. Bütün buluşlar bir "acaba" ile başladı.',
 'Yapay zekâ sihir değil, matematik. Ve sen matematiği öğreniyorsun.',
 'Algoritmalar insanlar tarafından yazılır. Bir gün senin adın da birinin altında olacak.',
 'Veri bilimi, sayılardan hikâye çıkarmaktır. Sen iyi bir hikâye anlatıcısısın.',
 'Her model bir hipotezdir. Test etmekten korkma.',
 'Doğruluk oranın düşük mü? Bu sadece başlangıç noktası.',
 'Baseline modelin ne kadar basit olursa, gelişimin o kadar görünür olur.',
 'Önce basit modeli dene. Karmaşıklık kazanılmış bir haktır.',
 'Verini tanımadan model kurma. Önce dinle, sonra konuş.',
 'Eksik değerler gibi eksik günler de olur. Önemli olan nasıl tamamladığın.',
 'Aykırı değerler bazen en ilginç hikâyeyi anlatır. Farklı olmaktan korkma.',
 'Korelasyon nedensellik değildir, ama çalışmak ile başarı arasında güçlü bir bağ var.',
 'Ortalama bir gün geçirdiysen sorun değil. Ortalamalar da yükselir.',
 'Standart sapman ne olursa olsun, senin yönün yukarı.',
 'Bugün bir şeyi otomatikleştir. Zamanını kendin için kazan.',
 'Terminal korkutucu görünür, ama o senin en güçlü dostun.',
 'Bir hata ayıklama oturumu, bir bulmaca çözmek gibidir. Tadını çıkar.',
 "Print ile debug yapmak da debug'dır. Utanma.",
 'Çalışan bir kod, mükemmel bir plandan iyidir.',
 'Önce çalıştır, sonra doğrula, sonra hızlandır.',
 'Kodunu yorumlarla açıkla. Üç ay sonraki sen yabancı biri olacak.',
 'Test yazmak, geleceğe karşı bir sigorta.',
 'Yazdığın her satır seni bir öncekinden daha iyi yapar.',
 "Notebook'unu temiz tut. Dağınık hücreler, dağınık düşünceler.",
 'Bir gün senin kodunu okuyacaklar. Gurur duyacakları bir şey bırak.',
 'Bu hafta sana zor gelen konu, gelecek ay en sevdiğin konu olabilir.',
 'Kendini başkalarının GitHub profiliyle kıyaslama. Herkesin başlangıcı farklı.',
 'Sosyal medyada gördüğün başarılar, binlerce görünmeyen saatin ürünü.',
 'Bugün sadece bir video izlesen bile, dünden daha fazlasını biliyorsun.',
 'Öğrenmek bir maraton. Hızını koru, suyunu iç, nefes al.',
 'Ara sıra durup ne kadar yol aldığına bak. Şaşıracaksın.',
 'Kendi koleksiyonuna bir sticker daha eklemek için bugün harika bir gün.',
 'Hedeflerini işaretlemenin verdiği his, en güzel motivasyondur.',
 'Bir hafta tamamladın mı? Kendini kutla. Sonra devam et.',
 'Ertelenen hafta kaybedilmiş hafta değildir. Planlar esneyebilir.',
 'Disiplin, ne istediğini hatırlamaktır.',
 'Başlamak için mükemmel anı bekleme. Mükemmel an, şu an.',
 'Bugün yapmazsan yarın da yapmazsın. Bugün yap.',
 'Sadece beş dakika başla. Beş dakika, yarım saate dönüşmeyi sever.',
 'Kodla geçirdiğin her saat, geleceğine yaptığın bir yatırım.',
 'Teknoloji değişir, öğrenme yeteneğin hep işine yarar.',
 'Yeni bir kütüphane öğrenmek, yeni bir dil öğrenmek gibi. İlk kelimeler zor, sonra akıcı.',
 'Dokümantasyon okumak bir süper güçtür. Çoğu insan bunu yapmaz.',
 'Hata mesajını sonuna kadar oku. Cevap genelde son satırdadır.',
 'Bilgisayarın her zaman tam olarak ne söylersen onu yapar. Sorun değil, iletişimi öğreniyorsun.',
 'Bugün bir kavramı kendi cümlelerinle yaz. Anladığını o zaman anlarsın.',
 'İyi bir soru sormak, cevabın yarısıdır.',
 'Yardım istemek zayıflık değil, akıllıca bir optimizasyondur.',
 'Bir topluluğa katıl. Birlikte öğrenmek daha hızlı ve daha eğlenceli.',
 'Bugün birine teşekkür et. Seni bu yola sokan herkese.',
 'Yapay zekâ insanlara yardım etmek için var. Senin de yapacakların insanlara dokunacak.',
 'Etik düşünen mühendis, geleceğin en değerli mühendisidir.',
 'Model adil mi? Bu soruyu sormayı hiç bırakma.',
 'Verinin arkasında insanlar var. Onlara saygıyla yaklaş.',
 'Teknik beceri kapıyı açar, iletişim becerisi içeri sokar.',
 'Bir şeyi basitçe anlatabiliyorsan, gerçekten anlamışsın demektir.',
 'Bugün ekrandan kalk, biraz yürü. En iyi fikirler bazen yürürken gelir.',
 'Su iç, gözlerini dinlendir, sonra devam et. Vücudun da ekibinin bir parçası.',
 'Kendine iyi bak. En önemli projen sensin.',
 'Mutlu bir zihin, daha iyi kod yazar.',
 'Bugün kendinle gurur duymak için bir sebep bul. Mutlaka vardır.',
 'Her gün aynı saatte çalışmak, beynine "şimdi öğrenme zamanı" demektir.',
 'Rutin sıkıcı değildir. Rutin, büyük işlerin gizli silahıdır.',
 'Hafta sonu da çalışabilirsin, dinlenebilirsin de. Dengeyi sen kur.',
 'Bir hedef koy, bir saat belirle, bir kahve al. Gerisi detay.',
 'Planına sadık kal, ama hayata da yer aç.',
 'Bazen en büyük ilerleme, bir konuyu bırakıp ertesi gün taze bir zihinle dönmektir.',
 'Yeterince iyi, mükemmelin düşmanı değil, dostudur.',
 'Hiçbir proje ilk hâlinde güzel değildir. Hepsi iterasyonla güzelleşir.',
 'Versiyon 1 utanç verici olmalı. Yoksa çok geç yayınlamışsındır.',
 'Geri bildirim bir hediyedir. Açmaktan korkma.',
 'Bir kod incelemesi, ücretsiz bir ders gibidir.',
 'Başkasının projesine katkı yapmak, en hızlı öğrenme yollarından biri.',
 'Açık kaynak dünyası seni bekliyor. Bir yazım hatası düzeltmek bile katkıdır.',
 'Bugün bir yıldız ver, bir issue aç, bir teşekkür yaz. Topluluk böyle büyür.',
 'Öğrendiklerini blog yazısına dönüştür. Yazmak, düşünmeyi netleştirir.',
 'Bugünün notları, yarının ders kitabı.',
 'Hayallerinin işi için gereken her beceriyi tek tek topluyorsun.',
 'Görüşmede "bunu nasıl yaptın?" diye sorduklarında anlatacak bir hikâyen olacak.',
 'Staj aramak yorucu olabilir, ama doğru kapı bir gün açılacak.',
 'Reddedilmek yönlendirilmektir. Doğru yer seni bekliyor.',
 'İlk işin, bu yıl attığın temellerin üzerine kurulacak.',
 'Bugün attığın adımlar, yarının kariyerinin taşları.',
 'Yapay zekâ mühendisi olmak bir unvan değil, her gün verdiğin bir karar.',
 'Bir yıl sonra bugüne bakıp "iyi ki başlamışım" diyeceksin.',
 'Kendine inan. Bu çizelgeyi yapan sen, bitirecek olan da sensin.',
 'Bugün harika bir gün. Çünkü bugün öğrenmeye devam ediyorsun.',
 'Sen sandığından çok daha yeteneklisin.',
 'Her sabah yeni bir epoch. Dünkü ağırlıklarınla, daha iyi bir sonuca.',
 'Sonsuz döngüden çıkmanın tek yolu bir koşul yazmaktır. Senin koşulun: asla vazgeçmemek.',
 'Hayat bir veri seti, sen de en iyi modeli eğitiyorsun.',
 "Bugün kendi learning rate'ini bul: kendini zorla ama yakma.",
 'Bugünün ağırlıkları, yarının tahminlerini belirler.',
 'Her gün biraz daha az loss, biraz daha fazla accuracy.',
 'Başarı bir hedef değil, bir eğitim döngüsü.',
 'Erken durdurma sadece modeller içindir. Sen devam et.',
 'Dropout gibi: bazen bir şeyleri bırakmak seni daha güçlü yapar.',
 'Batch normalization gibi dengeli ol: ne çok yüksek, ne çok düşük.',
 'Transfer learning gibi: geçmiş tecrübelerini yeni işlerine taşı.',
 "Embedding'ler gibi: her kelimenin bir anlamı, her günün bir değeri var.",
 'Attention is all you need. Bugün dikkatini tek bir işe ver.',
 "Bir transformer bile her token'a tek tek bakar. Sen de her güne.",
 'Büyük dil modelleri bile bir zamanlar rastgele ağırlıklardı.',
 'Bir yıl önce "tensör" kelimesi sana yabancıydı. Şimdi bak.',
 'Sen kodu değil, geleceği yazıyorsun.',
 'Bu yolun sonunda bambaşka biri olacaksın: daha bilgili, daha cesur, daha özgüvenli.',
 'Son haftalar en tatlısı. Neredeyse oradasın.',
 'Bitiş çizgisi görünüyor. Son bir gayret!',
 "Yıl boyunca topladığın sticker'lara bak. Her biri bir zafer.",
 'Bu programı bitirdin. Bir sonraki bölüm için hazırsın.',
 'Son gün yaklaşıyor. Bugünü de hakkıyla yaşa.',
 'Sen yaptın. Gerçekten yaptın. Tebrikler!']

STICKER_DEFS = '<defs>\n  <filter id="stkOut" x="-25%" y="-25%" width="150%" height="150%">\n    <feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d"/>\n    <feFlood flood-color="#ffffff"/><feComposite in2="d" operator="in" result="w"/>\n    <feGaussianBlur in="d" stdDeviation="2.5" result="b"/><feOffset in="b" dy="3" result="o"/>\n    <feFlood flood-color="#5a2a3c" flood-opacity=".28"/><feComposite in2="o" operator="in" result="s"/>\n    <feMerge><feMergeNode in="s"/><feMergeNode in="w"/><feMergeNode in="SourceGraphic"/></feMerge>\n  </filter>\n  <mask id="stkMoonMask" maskUnits="userSpaceOnUse" x="-10" y="-10" width="120" height="120"><rect x="-10" y="-10" width="120" height="120" fill="#fff"/><circle cx="72" cy="32" r="28" fill="#000"/></mask>\n</defs>'

STICKER_DATA = {'stickers': {'bell': {'name': 'Çan eğrisi',
                       'svg': '<path d="M4 86C26 86 30 16 50 16S74 86 96 86z" fill="#ffd166"/><path d="M4 '
                              '86h92" stroke="#f0b429" stroke-width="5" stroke-linecap="round"/><g '
                              'transform="translate(50 58) scale(0.75)"><ellipse cx="-9" cy="0" rx="3.4" '
                              'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                              'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                              'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                              'stroke="#2b1b22" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'},
              'bolt': {'name': 'Şimşek API',
                       'svg': '<path d="M60 4L16 56h28l-9 40 49-58H56z" fill="#ffd166" stroke="#ffb03b" '
                              'stroke-width="4" stroke-linejoin="round"/><g transform="translate(46 54) '
                              'scale(0.5)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                              'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                              'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                              'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                              'stroke="#2b1b22" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'},
              'book': {'name': 'Ders kitabı',
                       'svg': '<rect x="22" y="10" width="58" height="80" rx="8" fill="#ff9f6b"/><rect '
                              'x="26" y="76" width="54" height="12" rx="3" fill="#fff4e8"/><rect x="22" '
                              'y="10" width="11" height="80" rx="5" fill="#e9824f"/><path d="M62 10v22l6-5 6 '
                              '5V10" fill="#ff6b8b"/><g transform="translate(54 50) scale(0.78)"><ellipse '
                              'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                              'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                              'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" '
                              'cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" '
                              'rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                              'stroke="#2b1b22" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'},
              'brain': {'name': 'Minik beyin',
                        'svg': '<path d="M30 22c6-12 22-12 26-4 8-8 26-2 25 10 11 4 13 22 4 27 4 13-6 25-19 '
                               '21-6 9-23 9-27-1-14 2-25-10-18-23-11-8-4-25 9-30z" fill="#ffadc6"/><path '
                               'd="M24 42c6 2 10 0 12-4M74 34c-6 2-8 6-6 10M30 72c4-4 10-4 12 0M66 74c-2-6 '
                               '2-10 8-10" stroke="#f07ca0" stroke-width="3" fill="none" '
                               'stroke-linecap="round"/><g transform="translate(50 54) scale(0.7)"><ellipse '
                               'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                               'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                               'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                               'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                               'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 '
                               'Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'branch': {'name': 'Git dalı',
                         'svg': '<path d="M30 84V18M30 64c0-16 10-24 36-26" stroke="#f08a4b" '
                                'stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="30" '
                                'cy="84" r="9" fill="#ffb37a"/><circle cx="30" cy="18" r="9" '
                                'fill="#ffb37a"/><circle cx="68" cy="38" r="22" fill="#f08a4b"/><g '
                                'transform="translate(68 39) scale(0.72)"><ellipse cx="-9" cy="0" rx="3.4" '
                                'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'bubble': {'name': 'Hi! balonu',
                         'svg': '<path d="M14 14h72a9 9 0 0 1 9 9v42a9 9 0 0 1-9 9H42L22 92V74h-8a9 9 0 0 '
                                '1-9-9V23a9 9 0 0 1 9-9z" fill="#7cc6fe"/><text x="50" y="42" '
                                'text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" '
                                'font-size="21" fill="#fff">Hi!</text><g transform="translate(50 58) '
                                'scale(0.52)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'calendar': {'name': 'Takvim',
                           'svg': '<rect x="10" y="18" width="80" height="72" rx="11" fill="#fff" '
                                  'stroke="#eadde3" stroke-width="3"/><path d="M10 29a11 11 0 0 1 '
                                  '11-11h58a11 11 0 0 1 11 11v9H10z" fill="#ff6b8b"/><rect x="27" y="8" '
                                  'width="7" height="18" rx="3.5" fill="#8f879f"/><rect x="66" y="8" '
                                  'width="7" height="18" rx="3.5" fill="#8f879f"/><g transform="translate(50 '
                                  '63) scale(0.68)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                  'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                  'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                  'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                  'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                  'stroke-linecap="round"/></g>'},
              'camera': {'name': 'Kamera gözü',
                         'svg': '<rect x="30" y="16" width="26" height="16" rx="4" fill="#a78bfa"/><rect '
                                'x="8" y="26" width="84" height="60" rx="14" fill="#c4a8ff"/><circle cx="50" '
                                'cy="55" r="22" fill="#5b4a8a"/><circle cx="50" cy="55" r="14" '
                                'fill="#7cc6fe"/><circle cx="44" cy="49" r="4.5" fill="#fff"/><circle '
                                'cx="78" cy="38" r="4.5" fill="#ff6b8b"/><ellipse cx="20" cy="66" rx="5" '
                                'ry="3" fill="#ff7fa3"/><ellipse cx="80" cy="66" rx="5" ry="3" '
                                'fill="#ff7fa3"/>'},
              'candy': {'name': 'Bayram şekeri',
                        'svg': '<path d="M26 50L5 32v36zM74 50l21-18v36z" fill="#ff8fab"/><circle cx="50" '
                               'cy="50" r="29" fill="#ffb8cf"/><path d="M28 34c8 6 10 22 4 34M70 30c6 10 6 '
                               '28-2 40" stroke="#fff" stroke-width="5" fill="none" opacity=".85" '
                               'stroke-linecap="round"/><g transform="translate(50 52) scale(0.62)"><ellipse '
                               'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                               'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                               'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                               'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                               'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 '
                               'Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'chart': {'name': 'Grafik kuleleri',
                        'svg': '<rect x="12" y="54" width="22" height="34" rx="7" fill="#ffd166"/><rect '
                               'x="39" y="26" width="22" height="62" rx="7" fill="#ff8fab"/><rect x="66" '
                               'y="42" width="22" height="46" rx="7" fill="#7cc6fe"/><g '
                               'transform="translate(50 46) scale(0.5)"><ellipse cx="-9" cy="0" rx="3.4" '
                               'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                               'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                               'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g><path d="M50.0 2.0L52.4 7.8L58.6 8.2L53.8 '
                               '12.2L55.3 18.3L50.0 15.0L44.7 18.3L46.2 12.2L41.4 8.2L47.6 7.8z" '
                               'fill="#ffc83d" stroke="#ffc83d" stroke-width="3" stroke-linejoin="round"/>'},
              'cluster': {'name': 'Kümeler',
                          'svg': '<circle cx="32" cy="34" r="22" fill="#ff8fab"/><circle cx="72" cy="40" '
                                 'r="19" fill="#7cc6fe"/><circle cx="48" cy="74" r="19" fill="#ffd166"/><g '
                                 'transform="translate(32 36) scale(0.48)"><ellipse cx="-9" cy="0" rx="3.4" '
                                 'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                 'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                 'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                 'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                 'stroke-linecap="round"/></g><g transform="translate(72 42) '
                                 'scale(0.42)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                 'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                 'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                 'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                 'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                 'stroke-linecap="round"/></g><g transform="translate(48 76) '
                                 'scale(0.42)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                 'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                 'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                 'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                 'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                 'stroke-linecap="round"/></g>'},
              'coffee': {'name': 'Kahve molası',
                         'svg': '<path d="M76 44h2a10 10 0 0 1 0 20h-4" stroke="#f4a3b4" stroke-width="7" '
                                'fill="none"/><path d="M20 36h52v34a14 14 0 0 1-14 14H34a14 14 0 0 1-14-14z" '
                                'fill="#f4a3b4"/><ellipse cx="46" cy="36" rx="26" ry="6" '
                                'fill="#8a5a44"/><path d="M38 26c-4-5 4-8 0-14M54 26c-4-5 4-8 0-14" '
                                'stroke="#d8c5cd" stroke-width="3.5" fill="none" stroke-linecap="round"/><g '
                                'transform="translate(46 58) scale(0.78)"><ellipse cx="-9" cy="0" rx="3.4" '
                                'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'cookie': {'name': 'Un kurabiyesi',
                         'svg': '<circle cx="50" cy="50" r="42" fill="#d99a5b"/><circle cx="50" cy="50" '
                                'r="36" fill="#eab97f"/><g fill="#6b4226"><circle cx="30" cy="30" '
                                'r="4.5"/><circle cx="70" cy="28" r="4"/><circle cx="76" cy="64" '
                                'r="4.5"/><circle cx="26" cy="68" r="4"/><circle cx="52" cy="82" '
                                'r="3.5"/></g><g transform="translate(50 52) scale(0.74)"><ellipse cx="-9" '
                                'cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" '
                                'ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                                'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                                'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                                'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 '
                                '5 Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'crescent': {'name': 'Hilal',
                           'svg': '<circle cx="46" cy="54" r="38" fill="#ffb03b" '
                                  'mask="url(#stkMoonMask)"/><g transform="translate(30 62) '
                                  'scale(0.58)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                  'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                  'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                  'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                  'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                  'stroke-linecap="round"/></g><path d="M76.0 21.0L79.2 29.6L88.4 30.0L81.2 '
                                  '35.7L83.6 44.5L76.0 39.5L68.4 44.5L70.8 35.7L63.6 30.0L72.8 29.6z" '
                                  'fill="#ffd166" stroke="#ffd166" stroke-width="3" '
                                  'stroke-linejoin="round"/>'},
              'cube': {'name': 'NumPy küpü',
                       'svg': '<path d="M50 8l38 19-38 19-38-19z" fill="#9fdcff"/><path d="M12 27l38 '
                              '19v44L12 71z" fill="#4aa8e8"/><path d="M88 27L50 46v44l38-19z" '
                              'fill="#2f86c9"/><path d="M31 18l38 19M69 18L31 37" stroke="#cdeeff" '
                              'stroke-width="2"/><g transform="translate(31 60) scale(0.58)"><ellipse '
                              'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                              'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                              'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" '
                              'cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" '
                              'rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                              'stroke="#2b1b22" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'},
              'database': {'name': 'Veritabanı',
                           'svg': '<rect x="18" y="20" width="64" height="62" fill="#a78bfa"/><ellipse '
                                  'cx="50" cy="82" rx="32" ry="10" fill="#a78bfa"/><path d="M18 38a32 10 0 0 '
                                  '0 64 0M18 66a32 10 0 0 0 64 0" stroke="#7c5cd6" stroke-width="3" '
                                  'fill="none"/><ellipse cx="50" cy="20" rx="32" ry="10" fill="#d6c8ff"/><g '
                                  'transform="translate(50 52) scale(0.68)"><ellipse cx="-9" cy="0" rx="3.4" '
                                  'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                  'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                  'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                  'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                  'stroke-linecap="round"/></g>'},
              'flag': {'name': 'Bitiş bayrağı',
                       'svg': '<path d="M22 8v86" stroke="#8f879f" stroke-width="7" '
                              'stroke-linecap="round"/><path d="M26 12c20-9 36 9 62 0v42c-26 9-42-9-62 0z" '
                              'fill="#ff8fab"/><g transform="translate(56 33) scale(0.58)"><ellipse cx="-9" '
                              'cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" '
                              'ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                              'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" '
                              'cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" '
                              'rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                              'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                              'stroke-linecap="round"/></g><path d="M78.0 71.0L80.4 76.8L86.6 77.2L81.8 '
                              '81.2L83.3 87.3L78.0 84.0L72.7 87.3L74.2 81.2L69.4 77.2L75.6 76.8z" '
                              'fill="#ffd166" stroke="#ffd166" stroke-width="3" stroke-linejoin="round"/>'},
              'flame': {'name': 'Alev',
                        'svg': '<path d="M50 4c4 16 32 28 32 54a32 32 0 0 1-64 0c0-15 8-23 15-29 0 10 4 16 '
                               '10 18-6-14 0-31 7-43z" fill="#ff8a3d"/><path d="M50 46c2 9 16 13 16 28a16 16 '
                               '0 0 1-32 0c0-9 6-13 9-20 2 5 4 7 7 7z" fill="#ffd166"/><g '
                               'transform="translate(50 70) scale(0.55)"><ellipse cx="-9" cy="0" rx="3.4" '
                               'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                               'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                               'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'folder': {'name': 'Portföy klasörü',
                         'svg': '<path d="M6 22a6 6 0 0 1 6-6h25l9 9h42a6 6 0 0 1 6 6v54a6 6 0 0 1-6 6H12a6 '
                                '6 0 0 1-6-6z" fill="#ffc83d"/><rect x="6" y="34" width="88" height="56" '
                                'rx="7" fill="#ffdd6e"/><g transform="translate(50 60) scale(0.74)"><ellipse '
                                'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                                'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                                'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                                'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                                'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 '
                                '5 Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'forest': {'name': 'Rastgele orman',
                         'svg': '<rect x="20" y="62" width="9" height="24" rx="3" fill="#a0704f"/><rect '
                                'x="71" y="62" width="9" height="24" rx="3" fill="#a0704f"/><circle cx="24" '
                                'cy="54" r="19" fill="#4fae5a"/><circle cx="76" cy="54" r="19" '
                                'fill="#4fae5a"/><rect x="44" y="58" width="12" height="32" rx="4" '
                                'fill="#a0704f"/><circle cx="50" cy="40" r="27" fill="#6cc955"/><g '
                                'transform="translate(50 42) scale(0.68)"><ellipse cx="-9" cy="0" rx="3.4" '
                                'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'gradcap': {'name': 'Mezuniyet kepi',
                          'svg': '<path d="M26 42v22c0 12 48 12 48 0V42L50 52z" fill="#5c61a8"/><path d="M50 '
                                 '12L94 31 50 50 6 31z" fill="#4b4f8c"/><path d="M84 35v24" stroke="#ffd166" '
                                 'stroke-width="3.5"/><circle cx="84" cy="62" r="6" fill="#ffd166"/><g '
                                 'transform="translate(50 64) scale(0.62)"><ellipse cx="-9" cy="0" rx="3.4" '
                                 'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                 'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                 'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                 'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                 'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                 'stroke-linecap="round"/></g>'},
              'heart': {'name': 'Kalp',
                        'svg': '<path d="M50 90C19 67 5 51 5 32 5 18 16 7 30 7c9 0 16 5 20 12 4-7 11-12 '
                               '20-12 14 0 25 11 25 25 0 19-14 35-45 58z" fill="#ff8fab"/><g '
                               'transform="translate(50 42) scale(0.76)"><ellipse cx="-9" cy="0" rx="3.4" '
                               'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                               'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                               'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'icecream': {'name': 'Dondurma',
                           'svg': '<path d="M30 50h40L50 96z" fill="#f4c07a"/><path d="M38 58l20 20M62 58L44 '
                                  '80" stroke="#d9a05b" stroke-width="2.5"/><circle cx="50" cy="40" r="27" '
                                  'fill="#ff8fab"/><path d="M23 44c6 8 12 0 18 7s14-1 20 5 12-1 16-10" '
                                  'fill="#ff8fab"/><circle cx="54" cy="10" r="7" fill="#e5484d"/><path '
                                  'd="M54 4c2-4 6-4 8-4" stroke="#5fb84a" stroke-width="2.5" fill="none" '
                                  'stroke-linecap="round"/><g transform="translate(50 40) '
                                  'scale(0.64)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                  'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                  'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                  'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                  'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                  'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                  'stroke-linecap="round"/></g>'},
              'laptop': {'name': 'Mutlu laptop',
                         'svg': '<rect x="18" y="16" width="64" height="48" rx="8" fill="#5b6ee1"/><rect '
                                'x="24" y="22" width="52" height="36" rx="4" fill="#b4c1ff"/><path d="M8 '
                                '68h84l-6 14H14z" fill="#c9cfe6"/><rect x="40" y="72" width="20" height="4" '
                                'rx="2" fill="#9aa3c4"/><g transform="translate(50 39) scale(0.72)"><ellipse '
                                'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                                'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                                'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                                'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                                'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 '
                                '5 Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g><path d="M80 6c-3-4-10-1-7 4l7 7 '
                                '7-7c3-5-4-8-7-4z" fill="#ff6b8b"/>'},
              'lightbulb': {'name': 'Fikir ampulü',
                            'svg': '<g stroke="#ffc83d" stroke-width="4" stroke-linecap="round"><path d="M10 '
                                   '34h-6M96 34h-6M18 10l-5-5M82 10l5-5"/></g><path d="M50 6a31 31 0 0 0-18 '
                                   '56c4 3 6 7 6 12h24c0-5 2-9 6-12A31 31 0 0 0 50 6z" fill="#ffe066"/><rect '
                                   'x="37" y="76" width="26" height="14" rx="5" fill="#b9b2c9"/><path d="M41 '
                                   '83h18" stroke="#8f879f" stroke-width="2.5"/><g transform="translate(50 '
                                   '40) scale(0.74)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                   'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                   'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                   'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                   'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                   'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                   'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                   'stroke-linecap="round"/></g>'},
              'magnifier': {'name': 'Büyüteç',
                            'svg': '<path d="M64 64l22 22" stroke="#a0704f" stroke-width="13" '
                                   'stroke-linecap="round"/><circle cx="42" cy="42" r="31" fill="#9fdcff" '
                                   'stroke="#ff8fab" stroke-width="8"/><ellipse cx="30" cy="27" rx="8" '
                                   'ry="4" fill="#fff" opacity=".8" transform="rotate(-30 30 27)"/><g '
                                   'transform="translate(42 47) scale(0.68)"><ellipse cx="-9" cy="0" '
                                   'rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" '
                                   'ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                                   'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                                   'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                                   'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path '
                                   'd="M-4 5 Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                   'stroke-linecap="round"/></g>'},
              'matrix': {'name': 'Matris',
                         'svg': '<rect x="12" y="14" width="76" height="72" rx="16" fill="#c4a8ff"/><path '
                                'd="M28 26h-7v48h7M72 26h7v48h-7" stroke="#6b46c1" stroke-width="5" '
                                'fill="none" stroke-linecap="round" stroke-linejoin="round"/><g '
                                'fill="#6b46c1"><circle cx="36" cy="34" r="4"/><circle cx="64" cy="34" '
                                'r="4"/><circle cx="36" cy="70" r="4"/><circle cx="64" cy="70" r="4"/></g><g '
                                'transform="translate(50 51) scale(0.68)"><ellipse cx="-9" cy="0" rx="3.4" '
                                'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'medal': {'name': 'Madalya',
                        'svg': '<path d="M28 4h17l11 32H39zM72 4H55L44 36h17z" fill="#7cc6fe"/><path d="M45 '
                               '4h10l-5 14z" fill="#ff8fab"/><circle cx="50" cy="62" r="29" fill="#ffc83d" '
                               'stroke="#f0a91d" stroke-width="5"/><g transform="translate(50 62) '
                               'scale(0.62)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                               'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                               'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'megaphone': {'name': 'Duyuru megafonu',
                            'svg': '<path d="M84 34c6 5 6 24 0 30M91 26c10 9 10 38 0 46" stroke="#ff8fab" '
                                   'stroke-width="4" fill="none" stroke-linecap="round"/><path d="M30 60l7 '
                                   '24h11l-5-22" fill="#ff8a3d"/><path d="M18 38h14l42-24v72L32 62H18z" '
                                   'fill="#ffb03b"/><rect x="12" y="36" width="22" height="28" rx="7" '
                                   'fill="#ff8a3d"/><g transform="translate(55 50) scale(0.55)"><ellipse '
                                   'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                                   'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                                   'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                                   'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                                   'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path '
                                   'd="M-4 5 Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                   'stroke-linecap="round"/></g>'},
              'moon': {'name': 'Uykucu ay',
                       'svg': '<circle cx="46" cy="54" r="38" fill="#ffd166" mask="url(#stkMoonMask)"/><g '
                              'transform="translate(32 62) scale(0.62)"><path d="M-13 0q4 4 8 0M5 0q4 4 8 0" '
                              'stroke="#2b1b22" stroke-width="2.4" fill="none" '
                              'stroke-linecap="round"/><ellipse cx="-16" cy="7" rx="4.4" ry="2.6" '
                              'fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="7" rx="4.4" ry="2.6" '
                              'fill="#ff7fa3" opacity=".8"/><circle cx="0" cy="8" r="2.4" '
                              'fill="#2b1b22"/></g><text x="66" y="44" font-family="Arial, sans-serif" '
                              'font-weight="800" font-size="18" fill="#8f8cff">z</text><text x="80" y="28" '
                              'font-family="Arial, sans-serif" font-weight="800" font-size="13" '
                              'fill="#8f8cff">z</text>'},
              'panda': {'name': 'Pandas pandası',
                        'svg': '<circle cx="22" cy="24" r="13" fill="#2b1b22"/><circle cx="78" cy="24" '
                               'r="13" fill="#2b1b22"/><circle cx="50" cy="54" r="38" fill="#fff" '
                               'stroke="#eadde3" stroke-width="3"/><ellipse cx="35" cy="52" rx="9" ry="11.5" '
                               'fill="#2b1b22" transform="rotate(-25 35 52)"/><ellipse cx="65" cy="52" '
                               'rx="9" ry="11.5" fill="#2b1b22" transform="rotate(25 65 52)"/><circle '
                               'cx="36.5" cy="50" r="3.2" fill="#fff"/><circle cx="63.5" cy="50" r="3.2" '
                               'fill="#fff"/><ellipse cx="50" cy="63" rx="5" ry="3.6" fill="#2b1b22"/><path '
                               'd="M45 69q5 5 10 0" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/><ellipse cx="24" cy="68" rx="5" ry="3" '
                               'fill="#ff7fa3" opacity=".8"/><ellipse cx="76" cy="68" rx="5" ry="3" '
                               'fill="#ff7fa3" opacity=".8"/><path d="M82 92c4-12 10-16 12-28" '
                               'stroke="#5fb84a" stroke-width="5" fill="none" stroke-linecap="round"/><path '
                               'd="M90 74c6-2 8-8 6-12-6 0-8 6-6 12z" fill="#6cc955"/>'},
              'paper': {'name': 'CV sayfası',
                        'svg': '<path d="M22 6h40l20 20v64a5 5 0 0 1-5 5H22a5 5 0 0 1-5-5V11a5 5 0 0 1 5-5z" '
                               'fill="#fff" stroke="#eadde3" stroke-width="3"/><path d="M62 6v20h20" '
                               'fill="#f3e4ea"/><path d="M28 24h24M28 74h44M28 83h30" stroke="#e2cdd6" '
                               'stroke-width="4.5" stroke-linecap="round"/><g transform="translate(50 52) '
                               'scale(0.7)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                               'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                               'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'pencil': {'name': 'Sınav kalemi',
                         'svg': '<g transform="rotate(-38 50 50)"><rect x="37" y="6" width="26" height="64" '
                                'rx="5" fill="#ffd166"/><rect x="37" y="6" width="26" height="13" rx="5" '
                                'fill="#ff8fab"/><rect x="37" y="17" width="26" height="6" '
                                'fill="#c9cfe6"/><path d="M37 70h26L50 94z" fill="#f4d3a8"/><path d="M45.5 '
                                '85h9L50 94z" fill="#2b1b22"/><g transform="translate(50 46) '
                                'scale(0.58)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g></g>'},
              'robot': {'name': 'Robotçuk',
                        'svg': '<path d="M50 8v12" stroke="#8f879f" stroke-width="4"/><circle cx="50" cy="7" '
                               'r="6" fill="#ff6b8b"/><rect x="8" y="38" width="10" height="20" rx="5" '
                               'fill="#7d93b8"/><rect x="82" y="38" width="10" height="20" rx="5" '
                               'fill="#7d93b8"/><rect x="34" y="76" width="32" height="14" rx="5" '
                               'fill="#7d93b8"/><rect x="15" y="18" width="70" height="60" rx="17" '
                               'fill="#9fb4d6"/><rect x="23" y="28" width="54" height="38" rx="11" '
                               'fill="#eef4ff"/><g transform="translate(50 45) scale(0.7)"><ellipse cx="-9" '
                               'cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" '
                               'ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                               'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                               'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                               'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 '
                               'Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'rocket': {'name': 'Roket',
                         'svg': '<g transform="rotate(35 50 50)"><path d="M44 74c0 10 6 20 6 20s6-10 6-20z" '
                                'fill="#ffb03b"/><path d="M33 52l-13 20 15-4zM67 52l13 20-15-4z" '
                                'fill="#ff6b8b"/><path d="M50 2c17 12 21 36 17 60H33C29 38 33 14 50 2z" '
                                'fill="#fbf7ff" stroke="#eadde3" stroke-width="3"/><path d="M38 62h24l-3 '
                                '10H41z" fill="#ff8fab"/><circle cx="50" cy="32" r="13" fill="#9fdcff" '
                                'stroke="#c4a8ff" stroke-width="4"/><g transform="translate(50 32) '
                                'scale(0.42)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g></g>'},
              'seven': {'name': 'MNIST yedisi',
                        'svg': '<path d="M18 18h64L44 90" stroke="#c4a8ff" stroke-width="22" fill="none" '
                               'stroke-linecap="round" stroke-linejoin="round"/><rect x="74" y="66" '
                               'width="9" height="9" rx="1" fill="#ffd166"/><rect x="84" y="56" width="7" '
                               'height="7" rx="1" fill="#ff8fab"/><rect x="10" y="50" width="8" height="8" '
                               'rx="1" fill="#7cc6fe"/><g transform="translate(44 18) scale(0.46)"><ellipse '
                               'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                               'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                               'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                               'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                               'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 '
                               'Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'snake': {'name': 'Python yılanı',
                        'svg': '<ellipse cx="50" cy="80" rx="34" ry="13" fill="#5fb84a"/><ellipse cx="50" '
                               'cy="77" rx="22" ry="7" fill="#86d36b"/><rect x="39" y="40" width="22" '
                               'height="40" rx="11" fill="#5fb84a"/><circle cx="50" cy="36" r="23" '
                               'fill="#6cc955"/><circle cx="35" cy="20" r="3.2" fill="#ffd166"/><circle '
                               'cx="66" cy="23" r="2.6" fill="#ffd166"/><path d="M50 59v6m0 0l-3 4m3-4l3 4" '
                               'stroke="#e5484d" stroke-width="2.4" fill="none" stroke-linecap="round"/><g '
                               'transform="translate(50 38) scale(0.9)"><ellipse cx="-9" cy="0" rx="3.4" '
                               'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                               'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                               'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'},
              'sprout': {'name': 'Filiz',
                         'svg': '<path d="M50 52V26" stroke="#5fb84a" stroke-width="5"/><path d="M50 '
                                '34c-4-15-21-17-28-10 4 11 19 15 28 10zM50 30c4-15 23-19 30-10-4 11-21 15-30 '
                                '10z" fill="#6cc955"/><path d="M24 58h52l-6 34H30z" fill="#e9824f"/><rect '
                                'x="19" y="50" width="62" height="13" rx="5" fill="#ff9f6b"/><g '
                                'transform="translate(50 75) scale(0.55)"><ellipse cx="-9" cy="0" rx="3.4" '
                                'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                                'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                                'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                                'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                                'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g>'},
              'star': {'name': 'Yıldız',
                       'svg': '<path d="M50.0 6.0L62.3 35.0L93.7 37.8L70.0 58.5L77.0 89.2L50.0 73.0L23.0 '
                              '89.2L30.0 58.5L6.3 37.8L37.7 35.0z" fill="#ffd166" stroke="#ffd166" '
                              'stroke-width="3" stroke-linejoin="round"/><g transform="translate(50 56) '
                              'scale(0.7)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                              'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                              'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                              'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                              'stroke="#2b1b22" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'},
              'sun': {'name': 'Yaz güneşi',
                      'svg': '<g stroke="#ffb03b" stroke-width="7" stroke-linecap="round"><path d="M84.0 '
                             '50.0L96.0 50.0"/><path d="M74.0 74.0L82.5 82.5"/><path d="M50.0 84.0L50.0 '
                             '96.0"/><path d="M26.0 74.0L17.5 82.5"/><path d="M16.0 50.0L4.0 50.0"/><path '
                             'd="M26.0 26.0L17.5 17.5"/><path d="M50.0 16.0L50.0 4.0"/><path d="M74.0 '
                             '26.0L82.5 17.5"/></g><circle cx="50" cy="50" r="28" fill="#ffd166"/><g '
                             'transform="translate(50 52) scale(0.7)"><ellipse cx="-9" cy="0" rx="3.4" '
                             'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                             'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle cx="10" '
                             'cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" ry="2.6" '
                             'fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" ry="2.6" '
                             'fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" stroke="#2b1b22" '
                             'stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'},
              'tree': {'name': 'Karar ağacı',
                       'svg': '<rect x="43" y="60" width="14" height="30" rx="5" fill="#a0704f"/><circle '
                              'cx="50" cy="42" r="34" fill="#6cc955"/><circle cx="30" cy="22" r="5" '
                              'fill="#ff6b8b"/><circle cx="74" cy="26" r="5" fill="#ff6b8b"/><circle cx="76" '
                              'cy="58" r="4.5" fill="#ff6b8b"/><g transform="translate(50 46) '
                              'scale(0.74)"><ellipse cx="-9" cy="0" rx="3.4" ry="4.2" '
                              'fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                              'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                              'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                              'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                              'stroke="#2b1b22" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'},
              'trophy': {'name': 'Kupa',
                         'svg': '<path d="M28 18H15a11 11 0 0 0 13 20M72 18h13a11 11 0 0 1-13 20" '
                                'stroke="#ffc83d" stroke-width="6" fill="none"/><path d="M26 10h48v22a24 24 '
                                '0 0 1-48 0z" fill="#ffc83d"/><rect x="43" y="54" width="14" height="16" '
                                'fill="#f0a91d"/><rect x="28" y="70" width="44" height="18" rx="6" '
                                'fill="#a0704f"/><g transform="translate(50 30) scale(0.62)"><ellipse '
                                'cx="-9" cy="0" rx="3.4" ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" '
                                'rx="3.4" ry="4.2" fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" '
                                'fill="#fff"/><circle cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse '
                                'cx="-16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse '
                                'cx="16" cy="6" rx="4.4" ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 '
                                '5 Q0 9.5 4 5" stroke="#2b1b22" stroke-width="2.2" fill="none" '
                                'stroke-linecap="round"/></g><path d="M86.0 65.0L87.8 69.6L92.7 69.8L88.9 '
                                '72.9L90.1 77.7L86.0 75.0L81.9 77.7L83.1 72.9L79.3 69.8L84.2 69.6z" '
                                'fill="#ffd166" stroke="#ffd166" stroke-width="3" stroke-linejoin="round"/>'},
              'whale': {'name': 'Konteyner balinası',
                        'svg': '<path d="M58 28V16M58 18c-6-7-12-5-14 0M58 18c6-7 12-5 14 0" '
                               'stroke="#7cc6fe" stroke-width="4" fill="none" stroke-linecap="round"/><path '
                               'd="M20 58L4 40l3 28z" fill="#6fa8ff"/><rect x="40" y="24" width="11" '
                               'height="9" rx="2" fill="#ffd166"/><rect x="53" y="22" width="11" height="11" '
                               'rx="2" fill="#ff8fab"/><rect x="66" y="25" width="11" height="8" rx="2" '
                               'fill="#a78bfa"/><ellipse cx="56" cy="60" rx="38" ry="28" '
                               'fill="#6fa8ff"/><path d="M24 68c12 14 50 16 68 0" fill="#d6e6ff"/><g '
                               'transform="translate(64 54) scale(0.6)"><ellipse cx="-9" cy="0" rx="3.4" '
                               'ry="4.2" fill="#2b1b22"/><ellipse cx="9" cy="0" rx="3.4" ry="4.2" '
                               'fill="#2b1b22"/><circle cx="-8" cy="-1.6" r="1.2" fill="#fff"/><circle '
                               'cx="10" cy="-1.6" r="1.2" fill="#fff"/><ellipse cx="-16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><ellipse cx="16" cy="6" rx="4.4" '
                               'ry="2.6" fill="#ff7fa3" opacity=".8"/><path d="M-4 5 Q0 9.5 4 5" '
                               'stroke="#2b1b22" stroke-width="2.2" fill="none" '
                               'stroke-linecap="round"/></g>'}},
 'weeks': {'1': ['snake', 'branch', 'laptop', 'cookie'],
           '10': ['brain', 'robot', 'calendar'],
           '11': ['chart', 'brain', 'laptop'],
           '12': ['robot', 'paper', 'rocket'],
           '13': ['magnifier', 'bell', 'star'],
           '14': ['tree', 'forest', 'candy', 'crescent'],
           '15': ['cluster', 'matrix', 'brain'],
           '16': ['lightbulb', 'calendar', 'sprout'],
           '17': ['database', 'magnifier', 'coffee'],
           '18': ['pencil', 'book', 'coffee'],
           '19': ['moon', 'gradcap', 'heart'],
           '2': ['cube', 'matrix', 'laptop', 'coffee'],
           '20': ['robot', 'trophy', 'brain'],
           '21': ['laptop', 'heart', 'star'],
           '22': ['rocket', 'star', 'heart'],
           '23': ['branch', 'megaphone', 'heart'],
           '24': ['medal', 'crescent', 'candy'],
           '25': ['bubble', 'book', 'coffee'],
           '26': ['pencil', 'book', 'cookie'],
           '27': ['gradcap', 'moon', 'cookie'],
           '28': ['gradcap', 'star', 'icecream'],
           '29': ['sun', 'calendar', 'lightbulb'],
           '3': ['panda', 'database', 'magnifier'],
           '30': ['database', 'icecream', 'magnifier'],
           '31': ['robot', 'brain', 'coffee'],
           '32': ['bolt', 'laptop', 'star'],
           '33': ['whale', 'rocket', 'sun'],
           '34': ['medal', 'trophy', 'icecream'],
           '35': ['trophy', 'chart', 'sun'],
           '36': ['brain', 'bolt', 'star'],
           '37': ['flame', 'seven', 'robot'],
           '38': ['camera', 'flame', 'star'],
           '39': ['folder', 'paper', 'heart'],
           '4': ['chart', 'bell', 'coffee'],
           '40': ['flag', 'sprout', 'trophy', 'cookie'],
           '5': ['pencil', 'gradcap', 'coffee'],
           '6': ['gradcap', 'pencil', 'star'],
           '7': ['magnifier', 'chart', 'lightbulb'],
           '8': ['trophy', 'rocket', 'star', 'chart'],
           '9': ['matrix', 'paper', 'book']}}

DEFAULT_WEEKS = [{'courses': 'İleri Programlama, Veri Yapıları',
  'goals': 'Python temellerini gözden geçir (fonksiyon, sınıf, liste/sözlük). Git kur, GitHub hesabı aç, ilk '
           'repoyu oluştur.',
  'logs': [],
  'n': 1,
  'notes': '',
  'output': "GitHub'da 'ai-yol-haritasi' reposu",
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': 'Fonksiyon, sınıf, liste ve sözlük bölümlerini tekrar için kullan.',
           'k': 'Kaynak',
           't': 'Python resmi eğitimi',
           'u': 'https://docs.python.org/3/tutorial/'},
          {'d': 'Git komutlarını oyun gibi, görsel olarak öğreten site. Türkçe dil seçeneği var.',
           'k': 'Pratik',
           't': 'Learn Git Branching',
           'u': 'https://learngitbranching.js.org/'},
          {'d': "Git'in resmi kitabı. İlk iki bölüm bu hafta için yeterli.",
           'k': 'Kaynak',
           't': 'Pro Git (Türkçe)',
           'u': 'https://git-scm.com/book/tr/v2'},
          {'d': "Kurulumu ve ilk commit'i adım adım görmek istersen.",
           'k': 'Video',
           't': "Git ve GitHub'a giriş videoları",
           'u': 'https://www.youtube.com/results?search_query=git+github+dersleri+t%C3%BCrk%C3%A7e+ba%C5%9Flang%C4%B1%C3%A7'}],
  'start': '2026-12-07',
  'status': 'Devam ediyor',
  'tasks': [{'d': 'Fonksiyon, sınıf (class), liste ve sözlük konularını gözden geçir. Her konu için 2-3 '
                  'küçük alıştırma yaz; örneğin bir öğrenci listesini nota göre sıralayan fonksiyon ya da '
                  'kelime sayan bir sözlük.',
             'done': False,
             't': 'Python temellerini tekrar et'},
            {'d': "Git'i bilgisayarına kur. init, add, commit, status ve log komutlarını kendi bir "
                  'klasöründe dene. Amaç, kodunun her adımını kaydetmeyi alışkanlık hâline getirmek.',
             'done': False,
             't': "Git'i kur ve temel komutları öğren"},
            {'d': "'ai-yol-haritasi' adında bir repo aç ve içine bir README koy. Bu yıl yaptığın her "
                  'alıştırma buraya gidecek; staj başvurularında göstereceğin ilk yer burası olacak.',
             'done': False,
             't': 'GitHub hesabı aç ve ilk repoyu oluştur'}],
  'topic': 'Python tekrarı + Git'},
 {'courses': 'Veri Yapıları, İleri Programlama',
  'goals': 'NumPy dizileri, indeksleme, vektör işlemleri. Veri Yapıları/İleri Programlama ödevlerinden '
           "birini Python'la tekrar yaz.",
  'logs': [],
  'n': 2,
  'notes': '',
  'output': "NumPy alıştırma notebook'u",
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': "NumPy'nin resmi başlangıç rehberi; örneklerle ilerliyor.",
           'k': 'Kaynak',
           't': 'NumPy: absolute beginners',
           'u': 'https://numpy.org/doc/stable/user/absolute_beginners.html'},
          {'d': 'Kolaydan zora sıralanmış alıştırmalar. Her gün 5-10 tane çöz.',
           'k': 'Pratik',
           't': '100 NumPy alıştırması',
           'u': 'https://github.com/rougier/numpy-100'},
          {'d': 'Dizi ve vektör işlemlerini görsel olarak izlemek için.',
           'k': 'Video',
           't': 'NumPy eğitim videoları',
           'u': 'https://www.youtube.com/results?search_query=numpy+tutorial+for+beginners'}],
  'start': '2026-12-14',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Dizi (array) oluşturma, şekil (shape), indeksleme ve dilimleme (slicing) konularını '
                  'çalış. Python listesiyle NumPy dizisinin farkını küçük bir hız denemesiyle gör.',
             'done': False,
             't': 'NumPy dizilerini öğren'},
            {'d': "Toplama, çarpma, nokta çarpımı ve broadcasting'i örneklerle uygula. Makine öğrenmesindeki "
                  'hesapların neredeyse hepsi bu işlemlerden oluşur.',
             'done': False,
             't': 'Vektör işlemlerini dene'},
            {'d': "Veri Yapıları ya da İleri Programlama'dan bir ödevi seç ve Python + NumPy ile tekrar yaz. "
                  'Bildiğin bir problem üzerinden yeni aracı öğrenmek en hızlı yoldur.',
             'done': False,
             't': "Bir ders ödevini Python'la yeniden yaz"}],
  'topic': 'NumPy'},
 {'courses': 'Veri Tabanı ve Yönetimi',
  'goals': 'Pandas ile veri okuma, filtreleme, gruplama. Veri Tabanı dersinde yazdığın SQL sorgularının '
           "aynısını Pandas'ta yap.",
  'logs': [],
  'n': 3,
  'notes': '',
  'output': "Veri keşfi notebook'u (Pandas + SQL)",
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': "Pandas'ın en çok kullanılan işlemlerinin kısa özeti.",
           'k': 'Kaynak',
           't': '10 dakikada Pandas',
           'u': 'https://pandas.pydata.org/docs/user_guide/10min.html'},
          {'d': "SELECT, WHERE, GROUP BY ve JOIN'in Pandas karşılıkları yan yana. Bu haftanın hedefi için "
                'birebir.',
           'k': 'Kaynak',
           't': 'Pandas ile SQL karşılaştırması',
           'u': 'https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sql.html'},
          {'d': 'Tarayıcıda çalışan kısa dersler ve alıştırmalar; kurulum gerektirmiyor.',
           'k': 'Pratik',
           't': 'Kaggle Learn: Pandas',
           'u': 'https://www.kaggle.com/learn/pandas'}],
  'start': '2026-12-21',
  'status': 'Başlamadı',
  'tasks': [{'d': "Bir CSV dosyasını DataFrame'e oku. head, info ve describe ile verinin yapısını incele, "
                  'eksik değerleri bul.',
             'done': False,
             't': 'Pandas ile veri okumayı öğren'},
            {'d': 'Koşula göre satır seçmeyi, groupby ile özet çıkarmayı ve sıralamayı çalış. Bunlar bir '
                  'verinin hikâyesini anlamak için en çok kullanacağın işlemler.',
             'done': False,
             't': 'Filtreleme ve gruplama yap'},
            {'d': 'Veri Tabanı dersinde yazdığın SELECT, WHERE, GROUP BY ve JOIN sorgularının aynısını '
                  "Pandas'ta yaz. İki dünya arasındaki bağlantıyı kurmak sana iş görüşmelerinde de avantaj "
                  'sağlar.',
             'done': False,
             't': "SQL sorgularını Pandas'a çevir"}],
  'topic': 'Pandas + SQL bağlantısı'},
 {'courses': 'Olasılık ve İstatistik · Mazeret sınavları 29-31 Ara · Son ders günü 2 Ocak',
  'goals': 'Matplotlib/Seaborn temelleri. Olasılık-İstatistik dersindeki dağılımları (normal, binom) '
           "Python'da simüle et ve çiz. Final hazırlığına ağırlık ver.",
  'logs': [],
  'n': 4,
  'notes': '',
  'output': "Dağılım simülasyonları notebook'u",
  'phase': 'Ders',
  'plan': 4,
  'res': [{'d': 'Hangi veri için hangi grafiğin seçileceğini örneklerle anlatıyor.',
           'k': 'Kaynak',
           't': 'Seaborn eğitimi',
           'u': 'https://seaborn.pydata.org/tutorial.html'},
          {'d': 'Olasılık ve istatistik kavramlarını etkileşimli animasyonlarla gösteren site. Final '
                'çalışmasına da yardımcı olur.',
           'k': 'İlham',
           't': 'Seeing Theory',
           'u': 'https://seeing-theory.brown.edu/'},
          {'d': 'İstatistik kavramlarını çok sade anlatan bir kanal.',
           'k': 'Video',
           't': 'StatQuest: normal dağılım',
           'u': 'https://www.youtube.com/results?search_query=StatQuest+normal+distribution'}],
  'start': '2026-12-28',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Çizgi, sütun, histogram ve dağılım (scatter) grafiklerini çiz. Eksen adı, başlık ve renk '
                  'ekleyerek grafiği okunur hâle getirmeyi öğren.',
             'done': False,
             't': 'Matplotlib/Seaborn temellerini öğren'},
            {'d': 'Normal ve binom dağılımlardan NumPy ile örnek üret, histogramını çiz ve teorik eğriyle '
                  'karşılaştır. Dersteki formüllerin pratikte neye karşılık geldiğini görürsün.',
             'done': False,
             't': 'İstatistik dersindeki dağılımları simüle et'},
            {'d': 'Bu hafta okul önceliğin. Python çalışmasını kısa tut, final konularını tamamla.',
             'done': False,
             't': 'Final hazırlığına ağırlık ver'}],
  'topic': 'Görselleştirme + istatistik'},
 {'courses': 'Yarıyıl sonu sınavları (4-15 Ocak)',
  'goals': 'Finallere odaklan. Sadece günde 15-20 dk Python alıştırması.',
  'logs': [],
  'n': 5,
  'notes': '',
  'output': '',
  'phase': 'Final',
  'plan': 1,
  'res': [{'d': 'Günlük 15-20 dakikalık kısa alıştırmalar için ideal.',
           'k': 'Pratik',
           't': 'Exercism Python',
           'u': 'https://exercism.org/tracks/python'}],
  'start': '2027-01-04',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Bu hafta asıl işin sınavların. Yol haritası bekleyebilir.',
             'done': False,
             't': 'Finallere odaklan'},
            {'d': 'Bağı koparmamak için kısa bir alıştırma yeter. Örneğin bir algoritma sorusu çöz ya da bir '
                  "önceki haftanın notebook'unu gözden geçir.",
             'done': False,
             't': 'Günde 15-20 dk Python alıştırması yap'}],
  'topic': 'Hafif tekrar'},
 {'courses': 'Yarıyıl sonu sınavları (4-15 Ocak)',
  'goals': 'Finallere odaklan. Sadece günde 15-20 dk Python alıştırması.',
  'logs': [],
  'n': 6,
  'notes': '',
  'output': '',
  'phase': 'Final',
  'plan': 1,
  'res': [{'d': 'Kısa Python soruları; sınav arasında zihni dinlendirmek için.',
           'k': 'Pratik',
           't': 'HackerRank Python',
           'u': 'https://www.hackerrank.com/domains/python'}],
  'start': '2027-01-11',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Sınav haftasının ikinci yarısı. Enerjini derslere ayır.',
             'done': False,
             't': 'Finallere odaklan'},
            {'d': 'Küçük ama düzenli çalışma, tatilde hızlı başlamanı sağlar.',
             'done': False,
             't': 'Günde 15-20 dk Python alıştırması yap'}],
  'topic': 'Hafif tekrar'},
 {'courses': "Harf notları 21 Ocak'ta",
  'goals': 'İlgini çeken bir veri seti seç (ör. kiralık ev ilanları, futbol istatistikleri), temizle, analiz '
           'etmeye başla. Dönemde öğrendiğin istatistiği kullan.',
  'logs': [],
  'n': 7,
  'notes': '',
  'output': 'Proje 1 başlangıcı',
  'phase': 'Tatil',
  'plan': 15,
  'res': [{'d': 'Konu konu aranabilen binlerce veri seti. Popülerliğe göre sıralayıp ilham al.',
           'k': 'İlham',
           't': 'Kaggle veri setleri',
           'u': 'https://www.kaggle.com/datasets'},
          {'d': "İstanbul'a dair ulaşım, nüfus, çevre gibi verileri bulabileceğin yerli kaynak.",
           'k': 'İlham',
           't': 'İBB Açık Veri Portalı',
           'u': 'https://data.ibb.gov.tr/'},
          {'d': 'Dünya çapında sağlık, eğitim, enerji verileri ve bu verilerle yapılmış güzel grafikler.',
           'k': 'İlham',
           't': 'Our World in Data',
           'u': 'https://ourworldindata.org/'},
          {'d': 'Eksik değer, tarih ve metin temizliği için kısa bir kurs.',
           'k': 'Pratik',
           't': 'Kaggle Learn: veri temizleme',
           'u': 'https://www.kaggle.com/learn/data-cleaning'}],
  'start': '2027-01-18',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Seni gerçekten ilgilendiren bir konu bul: kiralık ev ilanları, futbol istatistikleri, '
                  'Spotify şarkıları gibi. Kaggle ve data.gov.tr iyi kaynaklar. İlgini çeken konu, projeyi '
                  'bitirmeni kolaylaştırır.',
             'done': False,
             't': 'Bir veri seti seç'},
            {'d': 'Eksik değerleri, yanlış tipleri ve tekrar eden satırları düzelt. Gerçek projelerde '
                  'zamanın çoğu bu aşamada geçer; ne yaptığını not al.',
             'done': False,
             't': 'Veriyi temizle'},
            {'d': 'Dönemde öğrendiğin istatistiği kullanarak 3-4 soru sor ve verinin cevabını ara. Örneğin '
                  "'Hangi semtte kira daha hızlı artıyor?'",
             'done': False,
             't': 'Analize başla'}],
  'topic': 'Mini proje 1: veri analizi'},
 {'courses': 'Bütünleme 25-31 Ocak (varsa önceliğin o)',
  'goals': "Analizi tamamla, grafiklerle bulguları anlat, README yaz ve GitHub'a koy.",
  'logs': [],
  'n': 8,
  'notes': '',
  'output': 'Proje 1: Keşifsel veri analizi',
  'phase': 'Tatil',
  'plan': 12,
  'res': [{'d': 'Her hafta yeni bir veri seti ve insanların yaptığı analizler. Bulgularını nasıl sunacağına '
                'dair fikir verir.',
           'k': 'İlham',
           't': 'TidyTuesday',
           'u': 'https://github.com/rfordatascience/tidytuesday'},
          {'d': "İyi bir README'nin hangi bölümleri içermesi gerektiğini gösteren kısa rehber.",
           'k': 'Kaynak',
           't': 'Make a README',
           'u': 'https://www.makeareadme.com/'}],
  'start': '2027-01-25',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Sorduğun soruların hepsine bir cevap bul ve her cevabı bir grafikle destekle.',
             'done': False,
             't': 'Analizi tamamla'},
            {'d': "Notebook'u biri okuyacakmış gibi düzenle: kısa açıklamalar, net grafikler, sonuç bölümü.",
             'done': False,
             't': 'Bulguları grafiklerle anlat'},
            {'d': 'Projenin amacını, veri kaynağını, nasıl çalıştırılacağını ve ana bulguları yaz. Bu senin '
                  'ilk portföy projen olacak.',
             'done': False,
             't': "README yaz ve GitHub'a koy"}],
  'topic': 'Mini proje 1: bitiriş'},
 {'courses': 'Kayıt yenileme ve ders seçimi 1-5 Şubat',
  'goals': "Vektörler, matrisler, matris çarpımı, özdeğer (3Blue1Brown 'Essence of Linear Algebra'). İlk CV "
           'taslağını hazırla.',
  'logs': [],
  'n': 9,
  'notes': '',
  'output': 'Matris işlemleri notları + CV taslağı',
  'phase': 'Tatil',
  'plan': 12,
  'res': [{'d': 'Lineer cebiri görsel olarak anlatan efsane seri. Bölümler 10-15 dakika.',
           'k': 'Video',
           't': '3Blue1Brown: Essence of Linear Algebra',
           'u': 'https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab'},
          {'d': 'Videoyla anlamadığın konuyu alıştırmalarla pekiştirmek için.',
           'k': 'Kaynak',
           't': 'Khan Academy: Lineer Cebir',
           'u': 'https://www.khanacademy.org/math/linear-algebra'},
          {'d': 'Temiz görünümlü CV şablonları; ilk taslağın için.',
           'k': 'Araç',
           't': 'Overleaf CV şablonları',
           'u': 'https://www.overleaf.com/gallery/tagged/cv'}],
  'start': '2027-02-01',
  'status': 'Başlamadı',
  'tasks': [{'d': "Vektörler, matrisler, matris çarpımı ve özdeğer konularını çalış. 3Blue1Brown'ın 'Essence "
                  "of Linear Algebra' serisi görsel olarak anlatıyor ve çok yardımcı.",
             'done': False,
             't': 'Lineer cebirin temellerini öğren'},
            {'d': 'Her konuyu NumPy ile kısa bir örnekle dene ve not al. Makine öğrenmesi modelleri arka '
                  'planda tam olarak bu işlemleri yapıyor.',
             'done': False,
             't': "Öğrendiklerini NumPy'da uygula"},
            {'d': "Eğitim, bildiğin araçlar (Python, Git, Pandas, SQL) ve Proje 1'i ekle. Tek sayfa ve sade "
                  'tut; staj başvurularında kullanacaksın.',
             'done': False,
             't': 'İlk CV taslağını hazırla'}],
  'topic': 'Lineer cebir + CV'},
 {'courses': 'Bahar dersleri başlıyor (8 Şubat) · Ekle-bırak 9-11 Şubat',
  'goals': 'Makine Öğrenmesi dersinin müfredatını al, kalan haftaları ona göre birlikte düzenleyelim. Temel '
           'kavramlar. Staj yapılabilecek şirketlerin listesini çıkar.',
  'logs': [],
  'n': 10,
  'notes': '',
  'output': 'Staj hedef listesi',
  'phase': 'Ders',
  'plan': 5,
  'res': [{'d': "Google'ın ücretsiz, kısa ve uygulamalı ML kursu. Temel kavramlar için mükemmel.",
           'k': 'Kaynak',
           't': 'Google Machine Learning Crash Course',
           'u': 'https://developers.google.com/machine-learning/crash-course'},
          {'d': 'İlk modelini birkaç saatte kurduğun pratik bir kurs.',
           'k': 'Pratik',
           't': 'Kaggle Learn: Intro to ML',
           'u': 'https://www.kaggle.com/learn/intro-to-machine-learning'},
          {'d': "'Yapay zeka stajyer', 'data science intern' gibi aramalarla staj listeni oluştur.",
           'k': 'Araç',
           't': 'LinkedIn İş İlanları',
           'u': 'https://www.linkedin.com/jobs/'},
          {'d': 'Türkçe, ücretsiz ve sertifikalı yapay zekâ ve veri bilimi eğitimleri.',
           'k': 'Kaynak',
           't': 'BTK Akademi',
           'u': 'https://www.btkakademi.gov.tr/'}],
  'start': '2027-02-08',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Müfredatı aldığında bana getir; kalan haftaları dersle uyumlu olacak şekilde birlikte '
                  'yeniden düzenleyelim.',
             'done': False,
             't': 'Makine Öğrenmesi dersinin müfredatını al'},
            {'d': 'Denetimli/denetimsiz öğrenme, özellik (feature), etiket (label), eğitim ve test verisi '
                  'kavramlarını anla. Sonraki haftaların hepsi bunların üzerine kurulu.',
             'done': False,
             't': 'Temel kavramları öğren'},
            {'d': 'Yapay zekâ ve veri alanında staj veren 15-20 şirket bul. Başvuru tarihlerini ve '
                  'istedikleri becerileri bir yere not et.',
             'done': False,
             't': 'Staj yapılabilecek şirketlerin listesini çıkar'}],
  'topic': 'Makine öğrenmesine giriş'},
 {'courses': 'Makine Öğrenmesi, Nümerik Analiz',
  'goals': "Kayıp fonksiyonu, gradyan inişi. NumPy ile sıfırdan lineer regresyon yaz (Nümerik Analiz'le "
           'bağlantılı).',
  'logs': [],
  'n': 11,
  'notes': '',
  'output': 'Sıfırdan lineer regresyon',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': 'Regresyonun mantığını adım adım anlatıyor.',
           'k': 'Video',
           't': 'StatQuest: lineer regresyon',
           'u': 'https://www.youtube.com/results?search_query=StatQuest+linear+regression'},
          {'d': 'Gradyan inişini sayılarla gösteren çok net bir anlatım.',
           'k': 'Video',
           't': 'StatQuest: gradient descent',
           'u': 'https://www.youtube.com/results?search_query=StatQuest+gradient+descent+step+by+step'},
          {'d': 'Kendi yazdığın modeli karşılaştıracağın kütüphanenin dokümantasyonu.',
           'k': 'Kaynak',
           't': 'Scikit-learn: doğrusal modeller',
           'u': 'https://scikit-learn.org/stable/modules/linear_model.html'}],
  'start': '2027-02-15',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Modelin ne kadar yanıldığını ölçen kayıp fonksiyonunu ve bu hatayı adım adım azaltan '
                  'gradyan inişini öğren. Nümerik Analiz dersiyle doğrudan bağlantılı.',
             'done': False,
             't': 'Kayıp fonksiyonu ve gradyan inişini anla'},
            {'d': "Hazır kütüphane kullanmadan modeli kendin kur ve eğit. Sonucu Scikit-learn'ün "
                  'LinearRegression sonucuyla karşılaştır; aynı çıkıyorsa doğru yapmışsın.',
             'done': False,
             't': 'NumPy ile sıfırdan lineer regresyon yaz'}],
  'topic': 'Doğrusal regresyon'},
 {'courses': 'Makine Öğrenmesi',
  'goals': 'Lojistik regresyon, Scikit-learn ile ilk sınıflandırma modeli. Staj başvurularına başla.',
  'logs': [],
  'n': 12,
  'notes': '',
  'output': "Sınıflandırma notebook'u (ör. Titanic)",
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': 'İlk sınıflandırma modelini kuracağın klasik başlangıç veri seti.',
           'k': 'Pratik',
           't': 'Kaggle: Titanic yarışması',
           'u': 'https://www.kaggle.com/competitions/titanic'},
          {'d': 'Sigmoid ve olasılık mantığını sade bir dille anlatıyor.',
           'k': 'Video',
           't': 'StatQuest: lojistik regresyon',
           'u': 'https://www.youtube.com/results?search_query=StatQuest+logistic+regression'},
          {'d': "Türkiye'deki staj ve yeni mezun ilanlarını takip edebileceğin platform.",
           'k': 'Araç',
           't': 'Youthall',
           'u': 'https://www.youthall.com/'}],
  'start': '2027-02-22',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Sınıflandırma probleminin regresyondan farkını ve sigmoid fonksiyonunun rolünü anla.',
             'done': False,
             't': 'Lojistik regresyonu öğren'},
            {'d': 'Titanic gibi bilinen bir veri setinde baştan sona bir model eğit: veriyi hazırla, modeli '
                  'eğit, tahmin yap, sonucu yorumla.',
             'done': False,
             't': 'Scikit-learn ile ilk sınıflandırma modelini kur'},
            {'d': "10. haftada çıkardığın listeden ilk başvuruları yap. CV'ne Proje 1'i ve bu haftanın "
                  "notebook'unu ekle.",
             'done': False,
             't': 'Staj başvurularına başla'}],
  'topic': 'Sınıflandırma + staj başvuruları'},
 {'courses': 'Makine Öğrenmesi',
  'goals': 'Train/test ayrımı, overfitting, cross-validation, metrikler (accuracy, precision, recall).',
  'logs': [],
  'n': 13,
  'notes': '',
  'output': '',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': "Train/test ayrımı ve cross-validation'ın görsellerle anlatımı.",
           'k': 'Kaynak',
           't': 'Scikit-learn: cross-validation',
           'u': 'https://scikit-learn.org/stable/modules/cross_validation.html'},
          {'d': 'Accuracy, precision, recall ve diğer metriklerin tanımları.',
           'k': 'Kaynak',
           't': 'Scikit-learn: model değerlendirme metrikleri',
           'u': 'https://scikit-learn.org/stable/modules/model_evaluation.html'},
          {'d': "Amazon'un etkileşimli makaleleri; metrikleri kaydırarak öğrenirsin.",
           'k': 'İlham',
           't': 'MLU-Explain: precision ve recall',
           'u': 'https://mlu-explain.github.io/precision-recall/'}],
  'start': '2027-03-01',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Modeli neden görmediği veriyle test etmen gerektiğini anla ve train_test_split ile '
                  'uygula.',
             'done': False,
             't': 'Train/test ayrımını öğren'},
            {'d': 'Modelin eğitim verisini ezberlediği durumu bir örnekle gör ve nasıl önleneceğini öğren.',
             'done': False,
             't': "Overfitting'i tanı"},
            {'d': "Cross-validation ile daha güvenilir sonuç almayı öğren. Accuracy, precision ve recall'u "
                  'hesapla ve hangisinin ne zaman önemli olduğunu not et.',
             'done': False,
             't': 'Cross-validation ve metrikleri uygula'}],
  'topic': 'Model değerlendirme'},
 {'courses': 'Ramazan Bayramı 9-11 Mart (8 Mart öğleden sonra başlar)',
  'goals': 'Ramazan Bayramı (9-11 Mart). Ağaç tabanlı modeller, önceki modellerle karşılaştırma.',
  'logs': [],
  'n': 14,
  'notes': '',
  'output': "Model karşılaştırma notebook'u",
  'phase': 'Bayram',
  'plan': 6,
  'res': [{'d': 'Ağacın veriyi nasıl böldüğünü animasyonla gösteriyor.',
           'k': 'İlham',
           't': 'MLU-Explain: karar ağacı',
           'u': 'https://mlu-explain.github.io/decision-tree/'},
          {'d': 'Ormanın neden tek ağaçtan iyi olduğunu görsel olarak anlatıyor.',
           'k': 'İlham',
           't': 'MLU-Explain: random forest',
           'u': 'https://mlu-explain.github.io/random-forest/'},
          {'d': 'Bayram haftasında rahat izlenecek kısa videolar.',
           'k': 'Video',
           't': 'StatQuest: decision trees',
           'u': 'https://www.youtube.com/results?search_query=StatQuest+decision+trees'}],
  'start': '2027-03-08',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Ağacın veriyi nasıl sorularla böldüğünü anla ve küçük bir ağacı çizdirip incele.',
             'done': False,
             't': 'Karar ağaçlarını öğren'},
            {'d': 'Birçok ağacı birleştirmenin neden daha iyi sonuç verdiğini gör. Bayram haftası olduğu '
                  'için tempoyu hafif tut.',
             'done': False,
             't': "Random forest'ı öğren"},
            {'d': "Aynı veri setinde lojistik regresyon, karar ağacı ve random forest'ı yan yana "
                  'karşılaştıran bir tablo hazırla.',
             'done': False,
             't': 'Önceki modellerle karşılaştır'}],
  'topic': 'Karar ağaçları & random forest'},
 {'courses': 'Makine Öğrenmesi',
  'goals': 'K-means, PCA (lineer cebirle bağlantısını kur).',
  'logs': [],
  'n': 15,
  'notes': '',
  'output': '',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': "PCA'yı etkileşimli grafiklerle anlatan kısa sayfa.",
           'k': 'İlham',
           't': 'Setosa: PCA görsel anlatım',
           'u': 'https://setosa.io/ev/principal-component-analysis/'},
          {'d': "PCA'nın matematiğini lineer cebirle bağlayarak anlatıyor.",
           'k': 'Video',
           't': 'StatQuest: PCA',
           'u': 'https://www.youtube.com/results?search_query=StatQuest+PCA+step+by+step'},
          {'d': 'Farklı kümeleme yöntemlerinin aynı veride nasıl davrandığını gösteren karşılaştırma.',
           'k': 'Kaynak',
           't': 'Scikit-learn: kümeleme',
           'u': 'https://scikit-learn.org/stable/modules/clustering.html'}],
  'start': '2027-03-15',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Etiketsiz veriyi benzer gruplara ayırmayı öğren ve küme sayısını seçmek için elbow '
                  'yöntemini dene.',
             'done': False,
             't': 'K-means kümelemeyi öğren'},
            {'d': 'Çok boyutlu veriyi az boyuta indirmeyi öğren. 9. haftadaki özdeğer konusuyla bağlantısını '
                  'kur; matematiği burada işe yarıyor.',
             'done': False,
             't': "PCA'yı öğren"}],
  'topic': 'Kümeleme & PCA'},
 {'courses': '',
  'goals': 'Uçtan uca ML projesi için konu ve veri seti seç (veri → model → arayüz).',
  'logs': [],
  'n': 16,
  'notes': '',
  'output': 'Proje 2 planı',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': 'İnsanların yayına aldığı binlerce ML uygulaması. Proje 2 için en iyi ilham kaynağı.',
           'k': 'İlham',
           't': 'Hugging Face Spaces',
           'u': 'https://huggingface.co/spaces'},
          {'d': 'Streamlit ile yapılmış uygulamalar; proje fikri ve arayüz örneği için.',
           'k': 'İlham',
           't': 'Streamlit galerisi',
           'u': 'https://streamlit.io/gallery'},
          {'d': 'Metin, görüntü ve tablo verileri; projene uygun veri bulmak için.',
           'k': 'İlham',
           't': 'Hugging Face veri setleri',
           'u': 'https://huggingface.co/datasets'}],
  'start': '2027-03-22',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Uçtan uca bir makine öğrenmesi projesi düşün: veri → model → arayüz. Gerçek bir '
                  'kullanıcının işine yarayacak bir fikir seç.',
             'done': False,
             't': "Proje 2'nin konusunu seç"},
            {'d': 'Verinin nereden geleceğini, ne kadar büyük olduğunu ve lisansını kontrol et.',
             'done': False,
             't': 'Veri setini belirle'},
            {'d': 'Projenin amacını, kullanacağın modeli ve haftalık adımları README taslağına yaz.',
             'done': False,
             't': 'Kısa bir plan yaz'}],
  'topic': 'Mini proje 2: plan'},
 {'courses': '',
  'goals': 'Veriyi topla ve temizle, keşifsel analiz.',
  'logs': [],
  'n': 17,
  'notes': '',
  'output': '',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': 'Modele girecek özellikleri seçmek ve üretmek için kısa kurs.',
           'k': 'Pratik',
           't': 'Kaggle Learn: Feature Engineering',
           'u': 'https://www.kaggle.com/learn/feature-engineering'}],
  'start': '2027-03-29',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Veriyi indir ya da topla; eksik ve hatalı değerleri düzelt. 7. haftadaki deneyimini '
                  'kullan.',
             'done': False,
             't': 'Veriyi topla ve temizle'},
            {'d': 'Grafiklerle veriyi tanı ve modele girecek özellikleri seç.',
             'done': False,
             't': 'Keşifsel analiz yap'}],
  'topic': 'Mini proje 2: veri'},
 {'courses': 'Vize haftası öncesi',
  'goals': 'Vizelere hazırlan, projeye sadece küçük dokunuşlar.',
  'logs': [],
  'n': 18,
  'notes': '',
  'output': '',
  'phase': 'Ders',
  'plan': 3,
  'res': [],
  'start': '2027-04-05',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Önümüzdeki hafta vize haftası. Önceliğin derslerin.',
             'done': False,
             't': 'Vizelere hazırlan'},
            {'d': "Projeyle bağı koparmamak için kısa işler yap; örneğin README'yi düzenle ya da kodu "
                  'temizle.',
             'done': False,
             't': 'Projeye sadece küçük dokunuşlar yap'}],
  'topic': 'Vize hazırlığı'},
 {'courses': 'Yarıyıl içi sınavlar (12-18 Nisan)',
  'goals': 'Vizelere odaklan.',
  'logs': [],
  'n': 19,
  'notes': '',
  'output': '',
  'phase': 'Vize',
  'plan': 1,
  'res': [],
  'start': '2027-04-12',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Bu hafta yol haritası mola veriyor. Sınavlarına odaklan.',
             'done': False,
             't': 'Vizelere odaklan'}],
  'topic': 'Mola'},
 {'courses': '23 Nisan resmi tatil',
  'goals': 'Birkaç model dene, en iyisini seç ve kaydet.',
  'logs': [],
  'n': 20,
  'notes': '',
  'output': '',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': 'Verine göre hangi modeli denemen gerektiğini gösteren akış şeması.',
           'k': 'Kaynak',
           't': 'Scikit-learn: model seçme haritası',
           'u': 'https://scikit-learn.org/stable/machine_learning_map.html'},
          {'d': 'Eğittiğin modeli dosyaya kaydedip arayüzde kullanmanın yolu.',
           'k': 'Kaynak',
           't': 'Scikit-learn: modeli kaydetme',
           'u': 'https://scikit-learn.org/stable/model_persistence.html'}],
  'start': '2027-04-19',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Projende en az 2-3 farklı modeli eğit ve aynı metriklerle karşılaştır.',
             'done': False,
             't': 'Birkaç model dene'},
            {'d': 'Sonucu en iyi olan modeli seç, neden seçtiğini not al ve joblib ya da pickle ile dosyaya '
                  'kaydet.',
             'done': False,
             't': 'En iyi modeli seç ve kaydet'}],
  'topic': 'Mini proje 2: model'},
 {'courses': 'Web Programlama · 1 Mayıs resmi tatil',
  'goals': "Streamlit veya Gradio ile arayüz yap (Web Programlama'da öğrendiklerini kullan).",
  'logs': [],
  'n': 21,
  'notes': '',
  'output': '',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': 'İlk uygulamanı birkaç satırda kurduğun başlangıç rehberi.',
           'k': 'Kaynak',
           't': 'Streamlit dokümantasyonu',
           'u': 'https://docs.streamlit.io/'},
          {'d': 'Modelin için hızlıca demo arayüzü hazırlamak istersen.',
           'k': 'Kaynak',
           't': 'Gradio hızlı başlangıç',
           'u': 'https://www.gradio.app/guides/quickstart'}],
  'start': '2027-04-26',
  'status': 'Başlamadı',
  'tasks': [{'d': "Kullanıcının veri girip tahmin alabildiği basit bir arayüz hazırla. Web Programlama'da "
                  'öğrendiklerin burada işe yarayacak.',
             'done': False,
             't': 'Streamlit veya Gradio ile arayüz yap'},
            {'d': 'Kaydettiğin modeli arayüzden çağır ve birkaç farklı girdiyle test et.',
             'done': False,
             't': 'Modeli arayüze bağla'}],
  'topic': 'Mini proje 2: arayüz'},
 {'courses': '',
  'goals': "Hugging Face Spaces'e yükle, README yaz.",
  'logs': [],
  'n': 22,
  'notes': '',
  'output': 'Proje 2: yayında olan ML uygulaması',
  'phase': 'Ders',
  'plan': 6,
  'res': [{'d': "Uygulamanı Spaces'e yüklemenin adımları.",
           'k': 'Kaynak',
           't': 'Hugging Face Spaces rehberi',
           'u': 'https://huggingface.co/docs/hub/spaces-overview'},
          {'d': "README'ye 'canlı demo', 'Python sürümü' gibi rozetler eklemek için.",
           'k': 'Araç',
           't': 'Shields.io rozetleri',
           'u': 'https://shields.io/'}],
  'start': '2027-05-03',
  'status': 'Başlamadı',
  'tasks': [{'d': "Uygulamanı Spaces'e koyarak herkesin linkle açabileceği hâle getir.",
             'done': False,
             't': "Hugging Face Spaces'e yükle"},
            {'d': 'Projenin ne yaptığını, nasıl kullanıldığını ve canlı linkini yaz. Ekran görüntüsü eklemek '
                  'projeyi çok daha çekici gösterir.',
             'done': False,
             't': 'README yaz'}],
  'topic': 'Mini proje 2: yayına alma'},
 {'courses': '',
  'goals': "Branch, pull request. Proje 2'yi LinkedIn'de paylaş.",
  'logs': [],
  'n': 23,
  'notes': '',
  'output': 'LinkedIn paylaşımı',
  'phase': 'Ders',
  'plan': 5,
  'res': [{'d': 'Branch, merge ve rebase bölümlerini bu hafta tamamla.',
           'k': 'Pratik',
           't': 'Learn Git Branching',
           'u': 'https://learngitbranching.js.org/'},
          {'d': 'Pull request açma ve birleştirme adımları.',
           'k': 'Kaynak',
           't': 'GitHub: pull request rehberi',
           'u': 'https://docs.github.com/en/pull-requests'},
          {'d': "Git'te bir şeyler ters gittiğinde ne yapacağını anlatan kısa kurtarma rehberi.",
           'k': 'Kaynak',
           't': 'Oh Shit, Git!?!',
           'u': 'https://ohshitgit.com/'}],
  'start': '2027-05-10',
  'status': 'Başlamadı',
  'tasks': [{'d': "Yeni bir özelliği ayrı bir branch'te geliştir, pull request aç ve birleştir. Takım "
                  'çalışmasında her gün kullanılan akış bu.',
             'done': False,
             't': "Git'te branch ve pull request'i öğren"},
            {'d': 'Ne yaptığını, neler öğrendiğini ve canlı linki kısa bir gönderiyle paylaş. Staj arayan '
                  'biri için görünürlük çok değerli.',
             'done': False,
             't': "Proje 2'yi LinkedIn'de paylaş"}],
  'topic': 'Git ileri seviye + paylaşım'},
 {'courses': 'Kurban Bayramı 16-19 Mayıs (15 Mayıs öğleden sonra başlar)',
  'goals': 'Kurban Bayramı (16-19 Mayıs). Başlangıç yarışmasına (ör. Titanic) bir gönderim yap.',
  'logs': [],
  'n': 24,
  'notes': '',
  'output': 'İlk Kaggle gönderimi',
  'phase': 'Bayram',
  'plan': 5,
  'res': [{'d': "Kaggle'ın tüm ücretsiz mikro kursları; eksik gördüğün konuyu buradan tamamla.",
           'k': 'Pratik',
           't': 'Kaggle Learn',
           'u': 'https://www.kaggle.com/learn'},
          {'d': 'İlk gönderimini burada yap.',
           'k': 'Pratik',
           't': 'Kaggle: Titanic yarışması',
           'u': 'https://www.kaggle.com/competitions/titanic'}],
  'start': '2027-05-17',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Yarışma, veri seti ve notebook bölümlerini incele. Bayram haftası olduğu için hafif bir '
                  'hafta.',
             'done': False,
             't': 'Kaggle hesabı aç ve platformu tanı'},
            {'d': 'Titanic gibi bir başlangıç yarışmasına 12. haftadaki modelinle ilk gönderimini yap ve '
                  'skorunu gör.',
             'done': False,
             't': 'Başlangıç yarışmasına bir gönderim yap'}],
  'topic': "Kaggle'a ilk bakış"},
 {'courses': 'Teknik İngilizce',
  'goals': 'Bir ML blog yazısı veya dokümantasyonu İngilizce oku ve özetle (Teknik İngilizce ile '
           'bağlantılı). Final hazırlığına başla.',
  'logs': [],
  'n': 25,
  'notes': '',
  'output': 'İngilizce kaynak özeti',
  'phase': 'Ders',
  'plan': 4,
  'res': [{'d': 'ML ve Transformer kavramlarını görsellerle anlatan, İngilizcesi rahat okunan yazılar.',
           'k': 'İlham',
           't': "Jay Alammar'ın blogu",
           'u': 'https://jalammar.github.io/'},
          {'d': 'Etkileşimli, çok kaliteli ML makaleleri.',
           'k': 'İlham',
           't': 'Distill',
           'u': 'https://distill.pub/'},
          {'d': 'Derin öğrenmenin önemli isimlerinden birinin yazıları.',
           'k': 'İlham',
           't': "Andrej Karpathy'nin blogu",
           'u': 'https://karpathy.github.io/'}],
  'start': '2027-05-24',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Bir blog yazısı ya da Scikit-learn dokümantasyonundan bir bölüm seç ve baştan sona oku.',
             'done': False,
             't': 'İngilizce bir ML kaynağı oku'},
            {'d': 'Ana fikirleri kendi cümlelerinle yaz. Teknik İngilizce dersiyle bağlantılı; sektörde '
                  'kaynakların çoğu İngilizce.',
             'done': False,
             't': 'Okuduğunu özetle'},
            {'d': 'Dönem sonu yaklaşıyor; çalışma planını derslere kaydır.',
             'done': False,
             't': 'Final hazırlığına başla'}],
  'topic': 'İngilizce kaynak okuma'},
 {'courses': 'Mazeret sınavları 1-3 Haziran · Son ders günü 4 Haziran',
  'goals': 'Final hazırlığı, kısa tekrarlar.',
  'logs': [],
  'n': 26,
  'notes': '',
  'output': '',
  'phase': 'Ders',
  'plan': 2,
  'res': [],
  'start': '2027-05-31',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Bu hafta okul önceliğin.', 'done': False, 't': 'Final hazırlığı yap'},
            {'d': "Dönem boyunca yazdığın notebook'lara göz at; öğrendiklerini tazele.",
             'done': False,
             't': 'Kısa tekrarlar yap'}],
  'topic': 'Final hazırlığı'},
 {'courses': 'Yarıyıl sonu sınavları (7-18 Haziran)',
  'goals': 'Finallere odaklan.',
  'logs': [],
  'n': 27,
  'notes': '',
  'output': '',
  'phase': 'Final',
  'plan': 1,
  'res': [],
  'start': '2027-06-07',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Bu hafta yol haritası mola veriyor.', 'done': False, 't': 'Finallere odaklan'}],
  'topic': 'Mola'},
 {'courses': 'Yarıyıl sonu sınavları (7-18 Haziran)',
  'goals': 'Finallere odaklan.',
  'logs': [],
  'n': 28,
  'notes': '',
  'output': '',
  'phase': 'Final',
  'plan': 1,
  'res': [],
  'start': '2027-06-14',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Sınav haftasının ikinci yarısı; derslerine odaklan.',
             'done': False,
             't': 'Finallere odaklan'}],
  'topic': 'Mola'},
 {'courses': "Harf notları 24 Haziran'da",
  'goals': 'Staj bulduysan çizelgeyi ona göre güncelleyelim. Gerçek bir problemi çözen kapsamlı bir proje '
           'seç, veri kaynağını belirle.',
  'logs': [],
  'n': 29,
  'notes': '',
  'output': 'Proje 3 planı (README taslağı)',
  'phase': 'Yaz',
  'plan': 15,
  'res': [{'d': 'Popüler ML projelerine göz atarak kapsamlı proje fikri bul.',
           'k': 'İlham',
           't': 'GitHub: machine-learning konusu',
           'u': 'https://github.com/topics/machine-learning'},
          {'d': 'Bir ML projesinin baştan sona (veri, model, test, yayın) nasıl kurulduğunu anlatan ücretsiz '
                'kaynak.',
           'k': 'Kaynak',
           't': 'Made With ML',
           'u': 'https://madewithml.com/'},
          {'d': 'Proje 3 için veri kaynağı ararken bak.',
           'k': 'İlham',
           't': 'Hugging Face veri setleri',
           'u': 'https://huggingface.co/datasets'}],
  'start': '2027-06-21',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Staj bulduysan haftalık çalışma saatlerini birlikte ona göre güncelleyelim.',
             'done': False,
             't': 'Yaz planını yap'},
            {'d': 'Gerçek bir problemi çözen kapsamlı bir proje bul. Bu proje portföyündeki en güçlü iş '
                  'olacak.',
             'done': False,
             't': "Proje 3'ün konusunu seç"},
            {'d': 'Verinin nereden geleceğini, düzenli güncellenip güncellenmediğini ve kullanım koşullarını '
                  'kontrol et.',
             'done': False,
             't': 'Veri kaynağını belirle'}],
  'topic': 'Yaz planı + Proje 3 konusu'},
 {'courses': 'Bütünleme 28 Haz-4 Tem (varsa önceliğin o)',
  'goals': 'Veriyi topla, temizle, keşifsel analiz yap. Gerekirse veriyi bir SQL veritabanında tut.',
  'logs': [],
  'n': 30,
  'notes': '',
  'output': '',
  'phase': 'Yaz',
  'plan': 12,
  'res': [{'d': "SQL'i tarayıcıda etkileşimli alıştırmalarla tazelemek için.",
           'k': 'Pratik',
           't': 'SQLBolt',
           'u': 'https://sqlbolt.com/'},
          {'d': 'Veriyi kurulum gerektirmeyen bir SQLite veritabanında tutmak için.',
           'k': 'Kaynak',
           't': 'Python sqlite3 modülü',
           'u': 'https://docs.python.org/3/library/sqlite3.html'}],
  'start': '2027-06-28',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Projenin verisini topla ve düzenle.', 'done': False, 't': 'Veriyi topla ve temizle'},
            {'d': 'Grafiklerle veriyi tanı ve önemli özellikleri belirle.',
             'done': False,
             't': 'Keşifsel analiz yap'},
            {'d': "Veri büyükse ya da düzenli güncelleniyorsa SQLite ya da PostgreSQL'de sakla. Veri Tabanı "
                  'dersindeki bilgini gerçek bir projede kullanırsın.',
             'done': False,
             't': 'Gerekirse veriyi SQL veritabanında tut'}],
  'topic': 'Proje 3: veri'},
 {'courses': '',
  'goals': 'Birkaç model dene, hiperparametre ayarı, sonuçları karşılaştır.',
  'logs': [],
  'n': 31,
  'notes': '',
  'output': '',
  'phase': 'Yaz',
  'plan': 15,
  'res': [{'d': "GridSearchCV ve RandomizedSearchCV'nin kullanımı.",
           'k': 'Kaynak',
           't': 'Scikit-learn: hiperparametre arama',
           'u': 'https://scikit-learn.org/stable/modules/grid_search.html'},
          {'d': 'Hiperparametre aramayı daha akıllı yapan popüler kütüphane.',
           'k': 'Araç',
           't': 'Optuna',
           'u': 'https://optuna.org/'}],
  'start': '2027-07-05',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Farklı model ailelerini aynı veride dene.', 'done': False, 't': 'Birkaç model dene'},
            {'d': 'GridSearchCV ya da RandomizedSearchCV ile en iyi ayarları ara.',
             'done': False,
             't': 'Hiperparametre ayarı yap'},
            {'d': 'Modelleri metriklerle bir tabloda karşılaştır ve seçimini gerekçesiyle yaz.',
             'done': False,
             't': 'Sonuçları karşılaştır'}],
  'topic': 'Proje 3: modelleme'},
 {'courses': '',
  'goals': 'FastAPI ile modeli bir API olarak sun.',
  'logs': [],
  'n': 32,
  'notes': '',
  'output': 'Çalışan API',
  'phase': 'Yaz',
  'plan': 15,
  'res': [{'d': 'Adım adım ilerleyen, çok iyi yazılmış resmi eğitim.',
           'k': 'Kaynak',
           't': 'FastAPI eğitimi',
           'u': 'https://fastapi.tiangolo.com/tutorial/'},
          {'d': 'Bir modeli API olarak sunmanın uçtan uca örneği.',
           'k': 'Video',
           't': 'FastAPI ile model servis etme',
           'u': 'https://www.youtube.com/results?search_query=fastapi+machine+learning+model+deployment+tutorial'}],
  'start': '2027-07-12',
  'status': 'Başlamadı',
  'tasks': [{'d': "Basit bir endpoint yazarak FastAPI'nin nasıl çalıştığını gör.",
             'done': False,
             't': "FastAPI'yi öğren"},
            {'d': "Girdi alıp tahmin döndüren bir /predict endpoint'i yaz ve otomatik oluşan dokümantasyon "
                  'sayfasından test et.',
             'done': False,
             't': 'Modeli bir API olarak sun'}],
  'topic': 'Proje 3: API'},
 {'courses': '',
  'goals': "Docker'a ilk giriş, arayüz ekle, yayına al, README'yi tamamla.",
  'logs': [],
  'n': 33,
  'notes': '',
  'output': 'Proje 3: yayında',
  'phase': 'Yaz',
  'plan': 15,
  'res': [{'d': "Docker'ın resmi başlangıç rehberi.",
           'k': 'Kaynak',
           't': 'Docker: başlangıç',
           'u': 'https://docs.docker.com/get-started/'},
          {'d': "API'n için Dockerfile yazmanın adımları.",
           'k': 'Kaynak',
           't': "FastAPI'yi Docker ile çalıştırma",
           'u': 'https://fastapi.tiangolo.com/deployment/docker/'},
          {'d': "Docker'lı uygulamanı ücretsiz olarak yayına almanın bir yolu.",
           'k': 'Kaynak',
           't': 'Hugging Face Spaces: Docker',
           'u': 'https://huggingface.co/docs/hub/spaces-sdks-docker'}],
  'start': '2027-07-19',
  'status': 'Başlamadı',
  'tasks': [{'d': "Docker'ın ne işe yaradığını öğren ve projen için bir Dockerfile yaz.",
             'done': False,
             't': "Docker'a ilk giriş yap"},
            {'d': "API'yi kullanan basit bir arayüz yap; Streamlit yeterli.",
             'done': False,
             't': 'Arayüz ekle'},
            {'d': "Uygulamayı internette çalışır hâle getir. README'ye mimariyi, kurulumu ve canlı linki "
                  'ekle.',
             'done': False,
             't': "Yayına al ve README'yi tamamla"}],
  'topic': 'Proje 3: yayına alma'},
 {'courses': '',
  'goals': "Bir yarışmaya ciddi katıl, başkalarının notebook'larını incele.",
  'logs': [],
  'n': 34,
  'notes': '',
  'output': 'Kaggle gönderimi',
  'phase': 'Yaz',
  'plan': 12,
  'res': [{'d': "'Playground' etiketli yarışmalar seviyene en uygun olanlar.",
           'k': 'Pratik',
           't': 'Kaggle yarışmaları',
           'u': 'https://www.kaggle.com/competitions'},
          {'d': "Yüksek oy almış notebook'ları okuyarak teknik öğren.",
           'k': 'İlham',
           't': 'Kaggle Code',
           'u': 'https://www.kaggle.com/code'}],
  'start': '2027-07-26',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Seviyene uygun, aktif bir Kaggle yarışması seç ve ilk çalışan çözümünü gönder.',
             'done': False,
             't': 'Bir yarışmaya ciddi katıl'},
            {'d': "Yüksek skorlu notebook'ları oku; senin yapmadığın neyi yapmışlar, not al.",
             'done': False,
             't': "Başkalarının notebook'larını incele"}],
  'topic': 'Kaggle'},
 {'courses': '',
  'goals': 'Skorunu iyileştir, öğrendiklerini not al.',
  'logs': [],
  'n': 35,
  'notes': '',
  'output': '',
  'phase': 'Yaz',
  'plan': 12,
  'res': [{'d': 'Yarışma forumlarında insanlar neyin işe yaradığını paylaşıyor.',
           'k': 'İlham',
           't': 'Kaggle tartışmaları',
           'u': 'https://www.kaggle.com/discussions'}],
  'start': '2027-08-02',
  'status': 'Başlamadı',
  'tasks': [{'d': "Öğrendiğin tekniklerden en az 2-3'ünü dene ve her denemenin skora etkisini kaydet.",
             'done': False,
             't': 'Skorunu iyileştir'},
            {'d': 'Neyin işe yaradığını, neyin yaramadığını kısa bir yazıda topla. İleride blog yazısına '
                  'dönüşebilir.',
             'done': False,
             't': 'Öğrendiklerini not al'}],
  'topic': 'Kaggle devam'},
 {'courses': '',
  'goals': 'Sinir ağı, perceptron, aktivasyon fonksiyonları, geri yayılım mantığı.',
  'logs': [],
  'n': 36,
  'notes': '',
  'output': '',
  'phase': 'Yaz',
  'plan': 12,
  'res': [{'d': 'Sinir ağlarını ve geri yayılımı görsel olarak anlatan seri.',
           'k': 'Video',
           't': '3Blue1Brown: Neural Networks',
           'u': 'https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi'},
          {'d': 'Tarayıcıda küçük bir sinir ağını kendin kurup eğitebileceğin etkileşimli araç.',
           'k': 'İlham',
           't': 'TensorFlow Playground',
           'u': 'https://playground.tensorflow.org/'},
          {'d': 'Geri yayılımı sıfırdan kodlayarak anlatan uzun ama çok öğretici bir video.',
           'k': 'Video',
           't': 'Karpathy: micrograd',
           'u': 'https://www.youtube.com/results?search_query=Andrej+Karpathy+spelled-out+intro+to+neural+networks+and+backpropagation+micrograd'}],
  'start': '2027-08-09',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Nöron, katman ve perceptron kavramlarını anla.',
             'done': False,
             't': 'Sinir ağının yapısını öğren'},
            {'d': "ReLU, sigmoid ve softmax'in ne işe yaradığını ve nerede kullanıldığını öğren.",
             'done': False,
             't': 'Aktivasyon fonksiyonlarını öğren'},
            {'d': 'Hatanın katmanlar boyunca geriye nasıl dağıtıldığını anla. 11. haftadaki gradyan inişinin '
                  'aynısı, sadece daha büyük ölçekte.',
             'done': False,
             't': 'Geri yayılımın mantığını kavra'}],
  'topic': 'Derin öğrenmeye giriş'},
 {'courses': '',
  'goals': 'Tensörler, basit bir sinir ağı ile MNIST.',
  'logs': [],
  'n': 37,
  'notes': '',
  'output': 'MNIST sınıflandırıcı',
  'phase': 'Yaz',
  'plan': 12,
  'res': [{'d': 'Tensörlerden ilk modeli eğitmeye kadar resmi başlangıç eğitimi.',
           'k': 'Kaynak',
           't': 'PyTorch: Learn the Basics',
           'u': 'https://pytorch.org/tutorials/beginner/basics/intro.html'},
          {'d': 'Ücretsiz, çok detaylı ve uygulamalı bir online kitap.',
           'k': 'Kaynak',
           't': 'Learn PyTorch for Deep Learning',
           'u': 'https://www.learnpytorch.io/'}],
  'start': '2027-08-16',
  'status': 'Başlamadı',
  'tasks': [{'d': "Tensör oluşturmayı, işlemleri ve NumPy'la farklarını öğren.",
             'done': False,
             't': 'PyTorch tensörlerini öğren'},
            {'d': 'El yazısı rakamları tanıyan küçük bir ağ kur, eğit ve doğruluğunu ölç.',
             'done': False,
             't': 'MNIST ile basit bir sinir ağı eğit'}],
  'topic': "PyTorch'a ilk bakış"},
 {'courses': '',
  'goals': 'CNN ile görüntü sınıflandırma (ör. CIFAR-10).',
  'logs': [],
  'n': 38,
  'notes': '',
  'output': 'CNN görüntü sınıflandırıcı',
  'phase': 'Yaz',
  'plan': 12,
  'res': [{'d': "Bir CNN'in her katmanında ne olduğunu etkileşimli olarak gösteriyor.",
           'k': 'İlham',
           't': 'CNN Explainer',
           'u': 'https://poloclub.github.io/cnn-explainer/'},
          {'d': 'Bu haftanın hedefinin birebir resmi örneği.',
           'k': 'Kaynak',
           't': 'PyTorch: CIFAR-10 eğitimi',
           'u': 'https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html'},
          {'d': "Görüntü işleme ve CNN'ler için en bilinen ders notları.",
           'k': 'Kaynak',
           't': 'Stanford CS231n notları',
           'u': 'https://cs231n.github.io/'}],
  'start': '2027-08-23',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Evrişim (convolution) ve havuzlama (pooling) katmanlarının görüntüde neyi yakaladığını '
                  'anla.',
             'done': False,
             't': "CNN'in mantığını öğren"},
            {'d': "CNN'i eğit, doğruluğunu ölç ve 37. haftadaki basit ağla karşılaştır.",
             'done': False,
             't': 'CIFAR-10 ile görüntü sınıflandırıcı kur'}],
  'topic': 'PyTorch: CNN'},
 {'courses': '',
  'goals': "GitHub repolarını düzenle, README'leri güzelleştir, LinkedIn ve CV'yi güncelle.",
  'logs': [],
  'n': 39,
  'notes': '',
  'output': 'Güncel portföy',
  'phase': 'Yaz',
  'plan': 10,
  'res': [{'d': 'Profil sayfana kendini tanıtan bir README eklemenin yolu.',
           'k': 'Kaynak',
           't': "GitHub profil README'si",
           'u': 'https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme'},
          {'d': "Proje README'lerini toparlamak için kontrol listesi.",
           'k': 'Kaynak',
           't': 'Make a README',
           'u': 'https://www.makeareadme.com/'},
          {'d': "README'lere profesyonel görünümlü rozetler eklemek için.",
           'k': 'Araç',
           't': 'Shields.io rozetleri',
           'u': 'https://shields.io/'}],
  'start': '2027-08-30',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Kullanmadığın dosyaları temizle, öne çıkarmak istediğin projeleri profilinde sabitle.',
             'done': False,
             't': 'GitHub repolarını düzenle'},
            {'d': 'Her projeye ekran görüntüsü, kısa açıklama ve sonuçlar ekle.',
             'done': False,
             't': "README'leri güzelleştir"},
            {'d': 'Yıl boyunca yaptığın projeleri, öğrendiğin araçları ve varsa stajını ekle.',
             'done': False,
             't': "LinkedIn ve CV'yi güncelle"}],
  'topic': 'Portföy düzenleme'},
 {'courses': '',
  'goals': 'Yılı değerlendir, 3. sınıf için alan seçimini düşün, yeni çizelgeyi planla.',
  'logs': [],
  'n': 40,
  'notes': '',
  'output': '3. sınıf planı',
  'phase': 'Yaz',
  'plan': 6,
  'res': [{'d': 'Yapay zekâ mühendisliğinin genel yol haritası; 3. sınıf planı için.',
           'k': 'İlham',
           't': 'roadmap.sh: AI Engineer',
           'u': 'https://roadmap.sh/ai-engineer'},
          {'d': 'Modelleri yayına alma ve işletme alanı ilgini çektiyse.',
           'k': 'İlham',
           't': 'roadmap.sh: MLOps',
           'u': 'https://roadmap.sh/mlops'},
          {'d': 'NLP, LLM, görüntü ve ses için ücretsiz kurslar; alan seçerken tadımlık olarak dene.',
           'k': 'Kaynak',
           't': 'Hugging Face Learn',
           'u': 'https://huggingface.co/learn'}],
  'start': '2027-09-06',
  'status': 'Başlamadı',
  'tasks': [{'d': 'Neler iyi gitti, nerede zorlandın, hangi konuları sevdin? Kısa bir yazıyla not al.',
             'done': False,
             't': 'Yılı değerlendir'},
            {'d': 'Görüntü işleme, doğal dil işleme, veri bilimi veya MLOps gibi alanlardan hangisi sana '
                  'daha yakın geldi, düşün.',
             'done': False,
             't': '3. sınıf için alan seçimini düşün'},
            {'d': 'Bunu birlikte yapalım; yeni yılın haftalık planını bu uygulamada kurarız.',
             'done': False,
             't': 'Yeni çizelgeyi planla'}],
  'topic': 'Değerlendirme'}]


WEEKS_FILE = Path(__file__).with_name("yol_haritasi_verilerim.json")
STICKERS: dict[str, dict] = STICKER_DATA["stickers"]
WEEK_STICKERS: dict[str, list[str]] = STICKER_DATA["weeks"]


# ---------------------------------------------------------------------------
# Veri
# ---------------------------------------------------------------------------
def load_weeks() -> list[dict]:
    if not WEEKS_FILE.exists():
        WEEKS_FILE.write_text(json.dumps(DEFAULT_WEEKS, ensure_ascii=False, indent=2), encoding="utf-8")
    weeks = json.loads(WEEKS_FILE.read_text(encoding="utf-8"))
    return sorted(weeks, key=lambda w: w["n"])


def save_weeks() -> None:
    WEEKS_FILE.write_text(
        json.dumps(st.session_state.weeks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def week(n: int) -> dict:
    return next(w for w in st.session_state.weeks if w["n"] == n)


def start_of(w: dict) -> date:
    return date.fromisoformat(w["start"])


def actual_hours(w: dict) -> float:
    return sum(float(log.get("h", 0)) for log in w.get("logs", []))


def fmt_h(h: float) -> str:
    return f"{h:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def fmt_d(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1][:3]}"


def current_week(weeks: list[dict]) -> tuple[dict, str, int]:
    """(hafta, durum, kalan gün) döndürür. durum: 'now' | 'before' | 'after'."""
    today = date.today()
    for w in weeks:
        s = start_of(w)
        if s <= today < s + timedelta(days=7):
            return w, "now", 0
    if today < start_of(weeks[0]):
        return weeks[0], "before", (start_of(weeks[0]) - today).days
    return weeks[-1], "after", 0


def has_sticker(w: dict) -> bool:
    return w.get("status") == "Tamamlandı" and w.get("sticker") in STICKERS


# ---------------------------------------------------------------------------
# Sticker'lar: her biri kendi filtresini taşıyan bağımsız bir SVG resmi
# ---------------------------------------------------------------------------
def sticker_img(sid: str, size: int, seed: int = 1) -> str:
    s = STICKERS.get(sid)
    if not s:
        return ""
    rot = ((seed * 37 + len(sid) * 13) % 15) - 7
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-9 -9 118 118" '
        f'width="{size * 2}" height="{size * 2}">{STICKER_DEFS}'
        f'<g filter="url(#stkOut)">{s["svg"]}</g></svg>'
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" width="{size}" height="{size}" '
        f'alt="{escape(s["name"])}" title="{escape(s["name"])}" '
        f'style="transform:rotate({rot}deg);vertical-align:middle">'
    )


# ---------------------------------------------------------------------------
# Günün sözü
# ---------------------------------------------------------------------------
def quote_index(day: date) -> int:
    k = (day - PROGRAM_START).days
    return 0 if k < 0 else k % len(QUOTES)


# ---------------------------------------------------------------------------
# Durum değiştirme yardımcıları
# ---------------------------------------------------------------------------
def set_status(n: int, status: str) -> None:
    w = week(n)
    was = w.get("status")
    w["status"] = status
    save_weeks()
    if status == "Tamamlandı" and was != "Tamamlandı" and not w.get("sticker"):
        st.session_state.picker_for = n


def toggle_task(n: int, i: int) -> None:
    w = week(n)
    w["tasks"][i]["done"] = st.session_state[f"task_{n}_{i}"]
    tasks = w["tasks"]
    all_done = bool(tasks) and all(t["done"] for t in tasks)
    if all_done and w["status"] != "Tamamlandı":
        set_status(n, "Tamamlandı")
        st.toast("Hafta tamamlandı! 🎉")
        return
    if not all_done and w["status"] == "Başlamadı" and any(t["done"] for t in tasks):
        w["status"] = "Devam ediyor"
    save_weeks()


def add_log(n: int, hours: float, note: str = "") -> None:
    w = week(n)
    w.setdefault("logs", []).append(
        {"id": uuid.uuid4().hex[:7], "d": date.today().isoformat(), "h": hours, "note": note}
    )
    if w["status"] == "Başlamadı":
        w["status"] = "Devam ediyor"
    save_weeks()
    st.toast(f"+{fmt_h(hours)} saat kaydedildi")


# ---------------------------------------------------------------------------
# Sayfa
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Yapay Zekâ Yol Haritam", page_icon="🗺️", layout="wide")

st.markdown(
    """
<style>
.stApp { background-color: #f8dde3;
  background-image: linear-gradient(rgba(170,70,100,.07) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(170,70,100,.07) 1px, transparent 1px);
  background-size: 24px 24px; }
.block-container { padding-top: 2rem; max-width: 1200px; }
h1, h2, h3 { color: #2a1a24; }
.quote { background: linear-gradient(120deg, #ff8fab, #c77dff); color: #fff; border-radius: 16px;
  padding: 20px 24px 20px 64px; position: relative; font-size: 22px; font-weight: 700; line-height: 1.3;
  box-shadow: 0 6px 20px rgba(199,80,130,.22); margin-bottom: 8px; }
.quote:before { content: "“"; position: absolute; left: 16px; top: -10px; font-size: 92px; opacity: .45; }
.card { background: #fff; border: 1px solid #efd5dc; border-radius: 12px; padding: 14px 16px; height: 100%; }
.card .lbl { font-size: 11.5px; letter-spacing: .08em; text-transform: uppercase; color: #9a7f8c; font-weight: 600; }
.card .v { font-size: 28px; font-weight: 700; color: #2a1a24; line-height: 1.2; }
.card .s { font-size: 13px; color: #5e4553; }
.bar { height: 6px; background: #efd5dc; border-radius: 3px; overflow: hidden; margin: 6px 0; }
.bar i { display: block; height: 100%; background: #2346d9; }
.chip { display: inline-block; padding: 1px 9px; border-radius: 999px; font-size: 12px; font-weight: 600; }
.res a { display: block; padding: 10px 12px; border: 1px solid #efd5dc; border-radius: 10px; background: #fff;
  text-decoration: none; color: #2a1a24; margin-bottom: 8px; }
.res a:hover { border-color: #2346d9; }
.res .t { font-weight: 600; color: #2346d9; }
.res .d { font-size: 13.5px; color: #5e4553; }
.row { display: flex; align-items: center; gap: 10px; }
.row .n { font-family: monospace; color: #9a7f8c; width: 24px; }
.row .t { font-weight: 600; }
.row .sub { font-size: 12.5px; color: #9a7f8c; }
.shelf img { margin-right: 2px; }
</style>
""",
    unsafe_allow_html=True,
)

if "weeks" not in st.session_state:
    st.session_state.weeks = load_weeks()
weeks: list[dict] = st.session_state.weeks
cur, cur_mode, days_left = current_week(weeks)
if "selected" not in st.session_state:
    st.session_state.selected = cur["n"]
if "quote_i" not in st.session_state:
    st.session_state.quote_i = quote_index(date.today())

# --- Başlık ve günün sözü ----------------------------------------------------
st.caption("7 Aralık 2026 → 12 Eylül 2027 · 40 hafta")
st.title("Yapay Zekâ Yol Haritam")

st.markdown(f'<div class="quote">{escape(QUOTES[st.session_state.quote_i])}</div>', unsafe_allow_html=True)
qa, qb, _ = st.columns([1, 1, 4])
today_q = quote_index(date.today())
if st.session_state.quote_i == today_q:
    if qa.button("Bir tane daha →"):
        st.session_state.quote_i = random.choice([i for i in range(len(QUOTES)) if i != today_q])
        st.rerun()
else:
    qa.caption("Bonus söz")
    if qb.button("Günün sözüne dön"):
        st.session_state.quote_i = today_q
        st.rerun()

# --- Özet kartları -----------------------------------------------------------
plan_total = sum(float(w.get("plan", 0)) for w in weeks)
act_total = sum(actual_hours(w) for w in weeks)
done = sum(1 for w in weeks if w.get("status") == "Tamamlandı")
late = sum(1 for w in weeks if w["n"] < cur["n"] and w.get("status") != "Tamamlandı")
next_out = next((w for w in weeks if w.get("output") and w.get("status") != "Tamamlandı"), None)
shelf = "".join(sticker_img(w["sticker"], 26, w["n"]) for w in weeks if has_sticker(w))

c1, c2, c3, c4 = st.columns(4)
week_sub = (f"Başlangıca {days_left} gün" if cur_mode == "before"
            else "Plan bitti" if cur_mode == "after" else cur["topic"])
c1.markdown(f'<div class="card"><div class="lbl">Şu an</div><div class="v">{cur["n"]}<small style="font-size:15px;color:#9a7f8c">/40</small></div><div class="s">{escape(week_sub)}</div></div>', unsafe_allow_html=True)
c2.markdown(f'<div class="card"><div class="lbl">Çalışılan saat</div><div class="v">{fmt_h(act_total)} / {fmt_h(plan_total)}</div><div class="bar"><i style="width:{min(100, act_total / plan_total * 100 if plan_total else 0):.1f}%"></i></div></div>', unsafe_allow_html=True)
c3.markdown(f'<div class="card"><div class="lbl">Tamamlanan hafta</div><div class="v">{done} / 40</div><div class="bar"><i style="width:{done / 40 * 100:.1f}%"></i></div><div class="s">{f"{late} geçmiş hafta açık" if late else "Geride kalan hafta yok"}</div><div class="shelf">{shelf}</div></div>', unsafe_allow_html=True)
out_title = escape(next_out["output"]) if next_out else "Hepsi tamam"
out_sub = f'{next_out["n"]}. hafta · {fmt_d(start_of(next_out))}' if next_out else ""
c4.markdown(f'<div class="card"><div class="lbl">Sıradaki çıktı</div><div class="v" style="font-size:18px">{out_title}</div><div class="s">{out_sub}</div></div>', unsafe_allow_html=True)

st.write("")


# --- Sticker seçme penceresi -------------------------------------------------
@st.dialog("Bu haftanın stickerı")
def sticker_picker(n: int) -> None:
    w = week(n)
    if w.get("status") == "Tamamlandı":
        st.subheader("Tebrikler, bu haftayı bitirdin!")
    st.caption(f"{n}. hafta · {w['topic']} — koleksiyonuna eklemek için birini seç.")
    options = WEEK_STICKERS.get(str(n), ["star", "heart", "cookie"])
    cols = st.columns(len(options))
    for i, (col, sid) in enumerate(zip(cols, options)):
        col.markdown(f'<div style="text-align:center">{sticker_img(sid, 84, n + i)}</div>', unsafe_allow_html=True)
        if col.button(STICKERS[sid]["name"], key=f"pick_{n}_{sid}", use_container_width=True,
                      type="primary" if w.get("sticker") == sid else "secondary"):
            w["sticker"] = sid
            save_weeks()
            st.session_state.picker_for = None
            st.toast(f"Sticker eklendi: {STICKERS[sid]['name']}")
            st.rerun()
    if st.button("Sonra seçerim"):
        st.session_state.picker_for = None
        st.rerun()


if st.session_state.get("picker_for"):
    sticker_picker(st.session_state.picker_for)

# --- Ana bölüm ---------------------------------------------------------------
left, right = st.columns([1.1, 1], gap="large")

with left:
    w = week(st.session_state.selected)
    n = w["n"]
    s = start_of(w)
    fg, bg = PHASE_COLORS.get(w["phase"], ("#555", "#eee"))
    is_cur = n == cur["n"]
    when = ("Sıradaki hafta · " + f"{days_left} gün sonra başlıyor") if is_cur and cur_mode == "before" else ("Bu hafta" if is_cur else f"{n}. hafta")

    with st.container(border=True):
        nav1, nav2, nav3, _ = st.columns([1, 1, 1, 3])
        if nav1.button("←", disabled=n <= 1, key="prev"):
            st.session_state.selected = n - 1
            st.rerun()
        if nav2.button("Bugün", disabled=is_cur, key="today"):
            st.session_state.selected = cur["n"]
            st.rerun()
        if nav3.button("→", disabled=n >= 40, key="next"):
            st.session_state.selected = n + 1
            st.rerun()

        st.markdown(
            f'<span style="color:#2346d9;font-weight:700;font-size:12px;letter-spacing:.08em;text-transform:uppercase">{escape(when)}</span> '
            f'<span class="chip" style="color:{fg};background:{bg}">{escape(w["phase"])}</span> '
            f'<span style="font-family:monospace;color:#5e4553">{fmt_d(s)} – {fmt_d(s + timedelta(days=6))}</span>',
            unsafe_allow_html=True,
        )
        st.subheader(w["topic"])
        if w.get("courses"):
            st.info(f"**Okul:** {w['courses']}")

        # Sticker
        if w.get("status") == "Tamamlandı":
            if has_sticker(w):
                sc1, sc2 = st.columns([1, 3])
                sc1.markdown(sticker_img(w["sticker"], 72, n), unsafe_allow_html=True)
                sc2.caption("Bu haftanın stickerı")
                sc2.markdown(f"**{STICKERS[w['sticker']]['name']}**")
                if sc2.button("Değiştir", key=f"chg_{n}"):
                    st.session_state.picker_for = n
                    st.rerun()
            elif st.button("Bu haftayı bitirdin! Sticker seç ✨", key=f"pickbtn_{n}"):
                st.session_state.picker_for = n
                st.rerun()

        # Durum (widget her çalıştırmada kayıttaki değerle eşitlenir)
        st.session_state[f"status_{n}"] = w.get("status", "Başlamadı")
        st.radio("Durum", STATUSES, horizontal=True, key=f"status_{n}",
                 on_change=lambda n=n: set_status(n, st.session_state[f"status_{n}"]))

        # Hedefler
        tasks = w.get("tasks", [])
        st.markdown(f"**Hedefler** · {sum(t['done'] for t in tasks)}/{len(tasks)}")
        for i, t in enumerate(tasks):
            tc, tx = st.columns([12, 1])
            st.session_state[f"task_{n}_{i}"] = t["done"]
            tc.checkbox(f"**{t['t']}**", key=f"task_{n}_{i}", on_change=toggle_task, args=(n, i))
            if t.get("d"):
                tc.caption(t["d"])
            if tx.button("🗑", key=f"del_task_{n}_{i}", help="Hedefi sil"):
                tasks.pop(i)
                save_weeks()
                st.rerun()
        with st.form(f"add_task_{n}", clear_on_submit=True, border=False):
            fa, fb = st.columns([4, 1])
            new_t = fa.text_input("Hedef ekle", placeholder="Hedef ekle…", label_visibility="collapsed")
            if fb.form_submit_button("Ekle") and new_t.strip():
                tasks.append({"t": new_t.strip(), "done": False})
                save_weeks()
                st.rerun()

        # Çalışma saati
        act, plan = actual_hours(w), float(w.get("plan", 0))
        st.markdown(f"**Çalışma saati** · {fmt_h(act)} / {fmt_h(plan)} saat planlı")
        st.progress(min(1.0, act / plan) if plan else 0.0)
        q1, q2, q3, _ = st.columns([1, 1, 1, 2])
        for col, h, label in ((q1, 0.5, "+30 dk"), (q2, 1.0, "+1 sa"), (q3, 2.0, "+2 sa")):
            if col.button(label, key=f"q_{n}_{h}"):
                add_log(n, h)
                st.rerun()
        with st.form(f"log_{n}", clear_on_submit=True, border=False):
            la, lb, lc = st.columns([1, 3, 1])
            hours = la.number_input("Saat", min_value=0.0, max_value=16.0, step=0.25, value=0.0,
                                    label_visibility="collapsed")
            note = lb.text_input("Not", placeholder="Ne çalıştın? (isteğe bağlı)", label_visibility="collapsed")
            if lc.form_submit_button("Kaydet"):
                if hours > 0:
                    add_log(n, hours, note.strip())
                    st.rerun()
                else:
                    st.warning("Önce saat gir (ör. 1,5)")
        for log in sorted(w.get("logs", []), key=lambda x: x["d"], reverse=True):
            la, lb, lc = st.columns([2, 6, 1])
            la.markdown(f"`{fmt_d(date.fromisoformat(log['d']))}` · **{fmt_h(log['h'])} sa**")
            lb.write(log.get("note", ""))
            if lc.button("🗑", key=f"del_log_{log['id']}", help="Kaydı sil"):
                w["logs"] = [x for x in w["logs"] if x["id"] != log["id"]]
                save_weeks()
                st.rerun()

        st.markdown(f"**Çıktı / proje:** {w.get('output') or '—'}")

        # Öneriler
        res = [r for r in w.get("res", []) if str(r.get("u", "")).startswith("https://")]
        if res:
            st.markdown("**Bu haftanın önerileri**")
            html = ""
            for r in res:
                rf, rb = RES_COLORS.get(r["k"], ("#555", "#eee"))
                html += (
                    f'<a href="{escape(r["u"])}" target="_blank" rel="noopener noreferrer">'
                    f'<span class="chip" style="color:{rf};background:{rb}">{escape(r["k"])}</span> '
                    f'<span class="t">{escape(r["t"])} ↗</span><div class="d">{escape(r["d"])}</div></a>'
                )
            st.markdown(f'<div class="res">{html}</div>', unsafe_allow_html=True)

        # Notlar
        notes = st.text_area("Notlarım", value=w.get("notes", ""), key=f"notes_{n}",
                             placeholder="Takıldığın yerler, faydalı linkler, fikirler…")
        if notes != w.get("notes", ""):
            w["notes"] = notes
            save_weeks()
            st.toast("Not kaydedildi")

with right:
    tab_weeks, tab_out = st.tabs(["Haftalar", "Çıktılar & projeler"])

    with tab_weeks:
        flt = st.radio("Filtre", ["Tümü", "Açık", "Tamamlandı", *PHASES], horizontal=True,
                       label_visibility="collapsed", key="filter")
        shown = [
            w for w in weeks
            if flt == "Tümü"
            or (flt == "Açık" and w.get("status") != "Tamamlandı")
            or (flt == "Tamamlandı" and w.get("status") == "Tamamlandı")
            or w["phase"] == flt
        ]
        if not shown:
            st.caption("Bu filtrede hafta yok.")
        last_month = None
        with st.container(height=760):
            for w in shown:
                s = start_of(w)
                month = f"{MONTHS[s.month - 1]} {s.year}"
                if month != last_month:
                    st.caption(month.upper())
                    last_month = month
                fg, bg = PHASE_COLORS.get(w["phase"], ("#555", "#eee"))
                stc = STATUS_COLORS.get(w.get("status", "Başlamadı"), "#888")
                now = ' <span style="color:#2346d9;font-weight:600">● şimdi</span>' if w["n"] == cur["n"] else ""
                stk = sticker_img(w["sticker"], 30, w["n"]) if has_sticker(w) else ""
                ra, rb = st.columns([6, 1])
                ra.markdown(
                    f'<div class="row"><span class="n">{w["n"]:02d}</span><div style="min-width:0">'
                    f'<div class="t">{escape(w["topic"])} {stk}</div>'
                    f'<div class="sub"><span class="chip" style="color:{fg};background:{bg}">{escape(w["phase"])}</span> '
                    f'{fmt_d(s)} · <span style="color:{stc};font-weight:600">{escape(w.get("status", ""))}</span>{now}</div>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
                if rb.button("Aç", key=f"open_{w['n']}",
                             type="primary" if w["n"] == st.session_state.selected else "secondary"):
                    st.session_state.selected = w["n"]
                    st.rerun()

    with tab_out:
        for w in (w for w in weeks if w.get("output")):
            mark = sticker_img(w["sticker"], 30, w["n"]) if has_sticker(w) else ("✅" if w.get("status") == "Tamamlandı" else "⚪")
            oa, ob = st.columns([6, 1])
            oa.markdown(
                f'<div class="row"><span>{mark}</span><div><div class="t">{escape(w["output"])}</div>'
                f'<div class="sub">{w["n"]}. hafta · {escape(w["topic"])} · {fmt_d(start_of(w))}</div></div></div>',
                unsafe_allow_html=True,
            )
            if ob.button("Aç", key=f"open_out_{w['n']}"):
                st.session_state.selected = w["n"]
                st.rerun()
