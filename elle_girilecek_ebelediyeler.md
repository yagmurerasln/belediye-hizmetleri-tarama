# Elle adres girilmesi gereken e-Belediye'ler

Kaynak: `docs/veri/ebelediye/okunamayanlar.json` (son tarama 2026-12-22 04:28 UTC). Adresler `tarayici/ebelediye_adresleri.json` dosyasına `"kisa-ad": "https://..."` biçiminde girilir; portalı yoksa `null` girilerek atlanır.

Her bölüm, belediyenin **e-Devlet'teki hizmet sayısına** göre çoktan aza sıralıdır (kaynak: `docs/veri/durum.json`, son tarama 2026-12-22 09:37 UTC). Eşit sayıda tür (Büyükşehir → İl → İlçe → Belde), sonra il ve ad sırası kullanılır. e-Devlet'te sayfası olmayan belediyeler 0 olarak gösterilir.

## 1. Portal hiç bulunamadı (635)

Elle adres girilmesi gereken asıl liste. Küçük beldelerin çoğunda e-Belediye hiç olmayabilir; öyleyse `null` girin.

Durum: 87 adres girildi, 8 `null`, 540 bekliyor.

| # | Kısa ad (JSON anahtarı) | Belediye | İl | Tür | e-Devlet hizmet | Adres | Not |
|--:|---|---|---|---|--:|---|---|
| 1 | `silivri-belediyesi` | Silivri Belediyesi | İstanbul | İlçe | 31 | https://ebys.silivri.bel.tr/ebelediye |  |
| 2 | `beylikduzu-belediyesi` | Beylikdüzü Belediyesi | İstanbul | İlçe | 30 | https://ebys.beylikduzu.bel.tr/ebelediye |  |
| 3 | `develi-belediyesi` | Develi Belediyesi | Kayseri | İlçe | 22 | https://ebelediye.develi.bel.tr/ |  |
| 4 | `bitlis-belediyesi` | Bitlis Belediyesi | Bitlis | İl | 18 | https://canli.belediye.gov.tr/vpos/debt-inquiry/natural-type-person-form?token=425221a4-b39a-42f3-a17e-9831442cf2f8 |  |
| 5 | `arac-belediyesi` | Araç Belediyesi | Kastamonu | İlçe | 18 | https://www.arac.bel.tr/ | E-belediye butonu altında |
| 6 | `tuzla-belediyesi` | Tuzla Belediyesi | İstanbul | İlçe | 18 | https://ebelediye.tuzla.bel.tr/ |  |
| 7 | `ulus-belediyesi` | Ulus Belediyesi | Bartın | İlçe | 17 | https://www.ulus.bel.tr/ | E-belediye butonu altında |
| 8 | `bulancak-belediyesi` | Bulancak Belediyesi | Giresun | İlçe | 17 | https://www.bulancak.bel.tr/ | Üstte e-imar vb var(?) |
| 9 | `sarkisla-belediyesi` | Şarkışla Belediyesi | Sivas | İlçe | 17 | https://sarkisla.bel.tr/ | Online işlemler altında |
| 10 | `cayiralan-belediyesi` | Çayıralan Belediyesi | Yozgat | İlçe | 17 | https://www.cayiralan.bel.tr/ | E-devlete yönlendiriyor |
| 11 | `siirt-belediyesi` | Siirt Belediyesi | Siirt | İl | 16 | https://www.siirt.bel.tr/ | Online ödeme altında birkaç hizmet var |
| 12 | `ayranci-belediyesi` | Ayrancı Belediyesi | Karaman | İlçe | 16 | https://www.ayranci.bel.tr/hizmetler | Hizmetlerimiz altında |
| 13 | `agli-belediyesi` | Ağlı Belediyesi | Kastamonu | İlçe | 16 | https://www.agli.bel.tr/e-belediye.php | Sayfa güncelleniyor |
| 14 | `korfez-belediyesi` | Körfez Belediyesi | Kocaeli | İlçe | 16 | https://www.korfez.bel.tr/e-belediye |  |
| 15 | `omerli-belediyesi` | Ömerli Belediyesi | Mardin | İlçe | 16 | http://www.omerli.bel.tr/ | Hizmetler butonunda tıklanmıyor |
| 16 | `akdagmadeni-belediyesi` | Akdağmadeni Belediyesi | Yozgat | İlçe | 16 | https://www.akdagmadeni.bel.tr/ | Sadece borç sorgulama ve ödeme butonu var |
| 17 | `kadikoy-belediyesi` | Kadıköy Belediyesi | İstanbul | İlçe | 16 | https://eybs.kadikoy.bel.tr/ebelediye |  |
| 18 | `usak-belediyesi` | Uşak Belediyesi | Uşak | İl | 15 | https://ebelediyem.usak.bel.tr/anasayfa |  |
| 19 | `aglasun-belediyesi` | Ağlasun Belediyesi | Burdur | İlçe | 15 | `null` |  |
| 20 | `baskil-belediyesi` | Baskil Belediyesi | Elazığ | İlçe | 15 | https://www.baskil.bel.tr/ | Hizmetler butonu altında |
| 21 | `palu-belediyesi` | Palu Belediyesi | Elazığ | İlçe | 15 | https://www.palu.bel.tr/ | E-belediye butonu altında |
| 22 | `tosya-belediyesi` | Tosya Belediyesi | Kastamonu | İlçe | 15 | https://tosya.bel.tr/ | E-devlete yönlendiriyor |
| 23 | `eregli-belediyesi` | Ereğli Belediyesi | Konya | İlçe | 15 | https://www.eregli.bel.tr/ | Borç ödeme adı altında |
| 24 | `anamur-belediyesi` | Anamur Belediyesi | Mersin | İlçe | 15 | https://anamur.bel.tr/e-belediye/ |  |
| 25 | `bolu-belediyesi` | Bolu Belediyesi | Bolu | İl | 14 | https://ebelediye.bolu.bel.tr/web/guest/2 |  |
| 26 | `yozgat-belediyesi` | Yozgat Belediyesi | Yozgat | İl | 14 | https://yozgat.bel.tr/ | E-Belediye altında az hizmet |
| 27 | `kartepe-belediyesi` | Kartepe Belediyesi | Kocaeli | İlçe | 14 | https://kartepe.bel.tr/icerik/e-hizmet |  |
| 28 | `altinordu-belediyesi` | Altınordu Belediyesi | Ordu | İlçe | 14 | https://www.altinordu.bel.tr/ | E-vatandaş butonu altında |
| 29 | `kadirli-belediyesi` | Kadirli Belediyesi | Osmaniye | İlçe | 14 | https://ebelediye.kadirli.bel.tr/anasayfa |  |
| 30 | `akyazi-belediyesi` | Akyazı Belediyesi | Sakarya | İlçe | 14 | https://www.akyazi.bel.tr/ | Hizmetler butonu altında |
| 31 | `kocaali-belediyesi` | Kocaali Belediyesi | Sakarya | İlçe | 14 | https://www.kocaali.bel.tr/index.php#ebelediye |  |
| 32 | `trabzon-ortahisar-belediyesi` | Trabzon Ortahisar Belediyesi | Trabzon | İlçe | 14 | https://onlineislemler.trabzonortahisar.bel.tr/omis/#/anasayfa |  |
| 33 | `uskudar-belediyesi` | Üsküdar Belediyesi | İstanbul | İlçe | 14 | https://ebelediye.uskudar.bel.tr/ |  |
| 34 | `tasoluk-belediyesi` | Taşoluk Belediyesi | Afyonkarahisar | Belde | 14 | https://tasoluk.bel.tr/hizmetler |  |
| 35 | `afyonkarahisar-belediyesi` | Afyonkarahisar Belediyesi | Afyonkarahisar | İl | 13 | https://ebelediye.afyon.bel.tr/anasayfa |  |
| 36 | `hamur-belediyesi` | Hamur Belediyesi | Ağrı | İlçe | 13 | `null` |  |
| 37 | `bilecik-sogut-belediyesi` | Bilecik Söğüt Belediyesi | Bilecik | İlçe | 13 | https://sogut.bel.tr/ | E-devlete yönlendiriyor |
| 38 | `egirdir-belediyesi` | Eğirdir Belediyesi | Isparta | İlçe | 13 | http://egirdir.bel.tr/ | Sadece tahsilat görebildim |
| 39 | `bunyan-belediyesi` | Bünyan Belediyesi | Kayseri | İlçe | 13 | https://bunyan.bel.tr/ | E-belediye butonu altında |
| 40 | `kayseri-hacilar-belediyesi` | Kayseri Hacılar Belediyesi | Kayseri | İlçe | 13 |  |  |
| 41 | `cumra-belediyesi` | Çumra Belediyesi | Konya | İlçe | 13 | https://hacilar.bel.tr/hizmetler/vergi-borcu-odeme/29/ | E-devlete yönlendiriyor |
| 42 | `fatsa-belediyesi` | Fatsa Belediyesi | Ordu | İlçe | 13 | https://www.fatsa.bel.tr/ | E-belediye butonu altında |
| 43 | `adapazari-belediyesi` | Adapazarı Belediyesi | Sakarya | İlçe | 13 | https://www.adapazari.bel.tr/hizmetler |  |
| 44 | `kapakli-belediyesi` | Kapaklı Belediyesi | Tekirdağ | İlçe | 13 | https://www.kapakli.bel.tr/hizmetlerimiz/e-belediye-1681468198 | E-devlete yönlendiriyor |
| 45 | `beyoglu-belediyesi` | Beyoğlu Belediyesi | İstanbul | İlçe | 13 | https://beyoglu.bel.tr/e-belediye/ |  |
| 46 | `deliilyas-belediyesi` | Deliilyas Belediyesi | Sivas | Belde | 13 | https://www.deliilyas.bel.tr/ | Online işlemler butonlarıyla. (e-devlet hizmetleri) |
| 47 | `gurcayir-belediyesi` | Gürçayır Belediyesi | Sivas | Belde | 13 | https://gurcayir.bel.tr/ | E-devlete yönlendiriyor |
| 48 | `batman-belediyesi` | Batman Belediyesi | Batman | İl | 12 | https://ebelediye.batman.bel.tr/tahsilat/login |  |
| 49 | `kutahya-belediyesi` | Kütahya Belediyesi | Kütahya | İl | 12 | https://www.kutahya.bel.tr/m/ebelediye.asp |  |
| 50 | `kizilcahamam-belediyesi` | Kızılcahamam Belediyesi | Ankara | İlçe | 12 | https://kizilcahamam.bel.tr/ | E-belediye butonu altında |
| 51 | `yenicaga-belediyesi` | Yeniçağa Belediyesi | Bolu | İlçe | 12 | https://www.yenicaga.bel.tr/ | İçişleri bakanlığına yönlendiriyor |
| 52 | `golhisar-belediyesi` | Gölhisar Belediyesi | Burdur | İlçe | 12 | https://www.golhisar.bel.tr/ | E-devlete yönlendiriyor |
| 53 | `kesan-belediyesi` | Keşan Belediyesi | Edirne | İlçe | 12 | https://www.kesan.bel.tr/ | E-devlete yönlendiriyor |
| 54 | `maltepe-belediyesi` | Maltepe Belediyesi | İstanbul | İlçe | 12 | https://ebys.maltepe.bel.tr/ebelediye |  |
| 55 | `menderes-belediyesi` | Menderes Belediyesi | İzmir | İlçe | 12 | https://e-belediye.menderes.bel.tr/ebelediye/ |  |
| 56 | `caydegirmeni-belediyesi` | Çaydeğirmeni Belediyesi | Zonguldak | Belde | 12 | https://caydegirmeni.bel.tr/ | Hizmetler butonu altında |
| 57 | `tillo-belediyesi` | Tillo Belediyesi | Siirt | İlçe | 11 | https://tillo.bel.tr/ | E-belediye butonu altında |
| 58 | `ergene-belediyesi` | Ergene Belediyesi | Tekirdağ | İlçe | 11 |  |  |
| 59 | `duzce-belediyesi` | Düzce Belediyesi | Düzce | İl | 10 | https://ebelediye.duzce.bel.tr/webportal/index.php |  |
| 60 | `elazig-belediyesi` | Elazığ Belediyesi | Elazığ | İl | 10 | https://www.elazig.bel.tr/e-belediye/ |  |
| 61 | `balya-belediyesi` | Balya Belediyesi | Balıkesir | İlçe | 10 |  |  |
| 62 | `karamanli-belediyesi` | Karamanlı Belediyesi | Burdur | İlçe | 10 |  |  |
| 63 | `darica-belediyesi` | Darıca Belediyesi | Kocaeli | İlçe | 10 |  |  |
| 64 | `karatay-belediyesi` | Karatay Belediyesi | Konya | İlçe | 10 |  |  |
| 65 | `ula-belediyesi` | Ula Belediyesi | Muğla | İlçe | 10 |  |  |
| 66 | `gaziosmanpasa-belediyesi` | Gaziosmanpaşa Belediyesi | İstanbul | İlçe | 10 | https://ebelediye.gaziosmanpasa.bel.tr/ |  |
| 67 | `haydarli-belediyesi` | Haydarlı Belediyesi | Afyonkarahisar | Belde | 10 |  |  |
| 68 | `cikrik-belediyesi` | Çıkrık Belediyesi | Afyonkarahisar | Belde | 10 |  |  |
| 69 | `sanliurfa-buyuksehir-belediyesi` | Şanlıurfa Büyükşehir Belediyesi | Şanlıurfa | Büyükşehir | 9 | https://ebelediyem.sanliurfa.bel.tr/anasayfa |  |
| 70 | `kirikkale-belediyesi` | Kırıkkale Belediyesi | Kırıkkale | İl | 9 | https://ebelediyem.kirikkale.bel.tr/anasayfa |  |
| 71 | `tokat-belediyesi` | Tokat Belediyesi | Tokat | İl | 9 | https://online.tokat.bel.tr/ |  |
| 72 | `sincan-belediyesi` | Sincan Belediyesi | Ankara | İlçe | 9 | https://www.sincan.bel.tr/ | E-belediye butonu altında |
| 73 | `milas-belediyesi` | Milas Belediyesi | Muğla | İlçe | 9 |  |  |
| 74 | `pamukova-belediyesi` | Pamukova Belediyesi | Sakarya | İlçe | 9 |  |  |
| 75 | `tusba-belediyesi` | Tuşba Belediyesi | Van | İlçe | 9 |  |  |
| 76 | `sakarya-buyuksehir-belediyesi` | Sakarya Büyükşehir Belediyesi | Sakarya | Büyükşehir | 8 | https://ebelediye.sakarya.bel.tr/ |  |
| 77 | `dicle-belediyesi` | Dicle Belediyesi | Diyarbakır | İlçe | 8 |  |  |
| 78 | `kiziltepe-belediyesi` | Kızıltepe Belediyesi | Mardin | İlçe | 8 |  |  |
| 79 | `bodrum-belediyesi` | Bodrum Belediyesi | Muğla | İlçe | 8 |  |  |
| 80 | `cayeli-belediyesi` | Çayeli Belediyesi | Rize | İlçe | 8 |  |  |
| 81 | `tinaztepe-belediyesi` | Tınaztepe Belediyesi | Afyonkarahisar | Belde | 8 |  |  |
| 82 | `beykoy-belediyesi` | Beyköy Belediyesi | Düzce | Belde | 8 |  |  |
| 83 | `kirikkale-hacilar-belediyesi` | Kırıkkale Hacılar Belediyesi | Kırıkkale | Belde | 8 |  |  |
| 84 | `atabagi-belediyesi` | Atabağı Belediyesi | Siirt | Belde | 8 |  |  |
| 85 | `amasya-belediyesi` | Amasya Belediyesi | Amasya | İl | 7 | https://webportal.amasya.bel.tr/engine/index.php |  |
| 86 | `osmaniye-belediyesi` | Osmaniye Belediyesi | Osmaniye | İl | 7 | `null` |  |
| 87 | `saricam-belediyesi` | Sarıçam Belediyesi | Adana | İlçe | 7 | https://www.saricam.bel.tr/hizmet-rehberi/e-belediye |  |
| 88 | `emirdag-belediyesi` | Emirdağ Belediyesi | Afyonkarahisar | İlçe | 7 | https://canli.belediye.gov.tr/vpos/debt-inquiry/natural-type-person-form?token=b4a8d52f-fffd-47ca-9fe2-dc48b3627a05 |  |
| 89 | `iscehisar-belediyesi` | İscehisar Belediyesi | Afyonkarahisar | İlçe | 7 | https://e-belediye.iscehisar.bel.tr/ |  |
| 90 | `iskenderun-belediyesi` | İskenderun Belediyesi | Hatay | İlçe | 7 |  |  |
| 91 | `catalca-belediyesi` | Çatalca Belediyesi | İstanbul | İlçe | 7 | https://ebld.catalca.bel.tr/ebelediye |  |
| 92 | `eyyubiye-belediyesi` | Eyyübiye Belediyesi | Şanlıurfa | İlçe | 7 |  |  |
| 93 | `burdur-belediyesi` | Burdur Belediyesi | Burdur | İl | 6 | https://webportal.burdur.bel.tr/engine/saysis.php?szbrtys=5JwM6B |  |
| 94 | `nevsehir-belediyesi` | Nevşehir Belediyesi | Nevşehir | İl | 6 | https://ebelediye.nevsehir.bel.tr/ |  |
| 95 | `artvin-kemalpasa-belediyesi` | Artvin Kemalpaşa Belediyesi | Artvin | İlçe | 6 |  |  |
| 96 | `akcakoca-belediyesi` | Akçakoca Belediyesi | Düzce | İlçe | 6 |  |  |
| 97 | `cayirli-belediyesi` | Çayırlı Belediyesi | Erzincan | İlçe | 6 |  |  |
| 98 | `kesap-belediyesi` | Keşap Belediyesi | Giresun | İlçe | 6 |  |  |
| 99 | `dilovasi-belediyesi` | Dilovası Belediyesi | Kocaeli | İlçe | 6 |  |  |
| 100 | `hendek-belediyesi` | Hendek Belediyesi | Sakarya | İlçe | 6 |  |  |
| 101 | `carsamba-belediyesi` | Çarşamba Belediyesi | Samsun | İlçe | 6 |  |  |
| 102 | `ilkadim-belediyesi` | İlkadım Belediyesi | Samsun | İlçe | 6 |  |  |
| 103 | `turkeli-belediyesi` | Türkeli Belediyesi | Sinop | İlçe | 6 |  |  |
| 104 | `niksar-belediyesi` | Niksar Belediyesi | Tokat | İlçe | 6 |  |  |
| 105 | `sivasli-belediyesi` | Sivaslı Belediyesi | Uşak | İlçe | 6 |  |  |
| 106 | `arzularkabakoy-belediyesi` | Arzularkabaköy Belediyesi | Gümüşhane | Belde | 6 |  |  |
| 107 | `kaytazdere-belediyesi` | Kaytazdere Belediyesi | Yalova | Belde | 6 |  |  |
| 108 | `mugla-buyuksehir-belediyesi` | Muğla Büyükşehir Belediyesi | Muğla | Büyükşehir | 5 | https://ebelediye.mugla.bel.tr/ |  |
| 109 | `van-buyuksehir-belediyesi` | Van Büyükşehir Belediyesi | Van | Büyükşehir | 5 | https://van.bel.tr/ |  |
| 110 | `artvin-belediyesi` | Artvin Belediyesi | Artvin | İl | 5 | https://online.artvin.bel.tr/ebelediye/ |  |
| 111 | `cifteler-belediyesi` | Çifteler Belediyesi | Eskişehir | İlçe | 5 |  |  |
| 112 | `belen-belediyesi` | Belen Belediyesi | Hatay | İlçe | 5 |  |  |
| 113 | `mersin-yenisehir-belediyesi` | Mersin Yenişehir Belediyesi | Mersin | İlçe | 5 |  |  |
| 114 | `ikizdere-belediyesi` | İkizdere Belediyesi | Rize | İlçe | 5 |  |  |
| 115 | `sarkoy-belediyesi` | Şarköy Belediyesi | Tekirdağ | İlçe | 5 |  |  |
| 116 | `esenkoy-belediyesi` | Esenköy Belediyesi | Yalova | Belde | 5 |  |  |
| 117 | `tavsanli-belediyesi` | Tavşanlı Belediyesi | Yalova | Belde | 5 |  |  |
| 118 | `sandikli-belediyesi` | Sandıklı Belediyesi | Afyonkarahisar | İlçe | 4 | https://www.sandikli.bel.tr/ | Online işlemler altında |
| 119 | `tatvan-belediyesi` | Tatvan Belediyesi | Bitlis | İlçe | 4 |  |  |
| 120 | `cardak-belediyesi` | Çardak Belediyesi | Denizli | İlçe | 4 |  |  |
| 121 | `alpu-belediyesi` | Alpu Belediyesi | Eskişehir | İlçe | 4 |  |  |
| 122 | `gordes-belediyesi` | Gördes Belediyesi | Manisa | İlçe | 4 |  |  |
| 123 | `tarsus-belediyesi` | Tarsus Belediyesi | Mersin | İlçe | 4 |  |  |
| 124 | `erbaa-belediyesi` | Erbaa Belediyesi | Tokat | İlçe | 4 |  |  |
| 125 | `geyikli-belediyesi` | Geyikli Belediyesi | Çanakkale | Belde | 4 |  |  |
| 126 | `siran-belediyesi` | Şiran Belediyesi | Gümüşhane | İlçe | 2 |  |  |
| 127 | `sorgun-belediyesi` | Sorgun Belediyesi | Yozgat | İlçe | 2 |  |  |
| 128 | `merzifon-belediyesi` | Merzifon Belediyesi | Amasya | İlçe | 1 | https://www.amasyaeo.org.tr/ |  |
| 129 | `kazimkarabekir-belediyesi` | Kazımkarabekir Belediyesi | Karaman | İlçe | 1 |  |  |
| 130 | `ferizli-belediyesi` | Ferizli Belediyesi | Sakarya | İlçe | 1 |  |  |
| 131 | `marmaraereglisi-belediyesi` | Marmaraereğlisi Belediyesi | Tekirdağ | İlçe | 1 |  |  |
| 132 | `sarikaya-belediyesi` | Sarıkaya Belediyesi | Yozgat | İlçe | 1 |  |  |
| 133 | `kuleonu-belediyesi` | Kuleönü Belediyesi | Isparta | Belde | 1 |  |  |
| 134 | `yazihuyuk-belediyesi` | Yazıhüyük Belediyesi | Nevşehir | Belde | 1 |  |  |
| 135 | `edikli-belediyesi` | Edikli Belediyesi | Niğde | Belde | 1 |  |  |
| 136 | `feke-belediyesi` | Feke Belediyesi | Adana | İlçe | 0 | https://www.feke.bel.tr/hizmetler |  |
| 137 | `gerger-belediyesi` | Gerger Belediyesi | Adıyaman | İlçe | 0 | https://www.gerger.bel.tr/ | Hizmetlerimiz altında |
| 138 | `samsat-belediyesi` | Samsat Belediyesi | Adıyaman | İlçe | 0 | `null` |  |
| 139 | `tut-belediyesi` | Tut Belediyesi | Adıyaman | İlçe | 0 | https://www.tut.bel.tr/ | Hizmetlerimiz altında |
| 140 | `celikhan-belediyesi` | Çelikhan Belediyesi | Adıyaman | İlçe | 0 |  | İçişlerine yönlendiriyor |
| 141 | `afyonkarahisar-bayat-belediyesi` | Bayat Belediyesi | Afyonkarahisar | İlçe | 0 | https://www.bayat.bel.tr/hizmetler |  |
| 142 | `hocalar-belediyesi` | Hocalar Belediyesi | Afyonkarahisar | İlçe | 0 | `null` |  |
| 143 | `kiziloren-belediyesi` | Kızılören Belediyesi | Afyonkarahisar | İlçe | 0 | `null` |  |
| 144 | `sinanpasa-belediyesi` | Sinanpaşa Belediyesi | Afyonkarahisar | İlçe | 0 | https://www.sinanpasa.bel.tr/ | Hizmetler altında |
| 145 | `ihsaniye-belediyesi` | İhsaniye Belediyesi | Afyonkarahisar | İlçe | 0 | `null` |  |
| 146 | `agacoren-belediyesi` | Ağaçören Belediyesi | Aksaray | İlçe | 0 | https://ebelediye.agacoren.bel.tr/ | Siteye şu an ulaşılamıyor |
| 147 | `gulagac-belediyesi` | Gülağaç Belediyesi | Aksaray | İlçe | 0 | https://www.gulagac.bel.tr/hizmetler |  |
| 148 | `sariyahsi-belediyesi` | Sarıyahşi Belediyesi | Aksaray | İlçe | 0 | https://www.sariyahsi.bel.tr/ | E-belediye butonu altında |
| 149 | `evren-belediyesi` | Evren Belediyesi | Ankara | İlçe | 0 | https://evren.bel.tr/ | Hizmetlerimiz ve fotoğrafın altında birkaç tane var |
| 150 | `ibradi-belediyesi` | İbradı Belediyesi | Antalya | İlçe | 0 | https://www.ibradi.bel.tr/hizmetler |  |
| 151 | `damal-belediyesi` | Damal Belediyesi | Ardahan | İlçe | 0 |  |  |
| 152 | `posof-belediyesi` | Posof Belediyesi | Ardahan | İlçe | 0 |  |  |
| 153 | `cildir-belediyesi` | Çıldır Belediyesi | Ardahan | İlçe | 0 |  |  |
| 154 | `ardanuc-belediyesi` | Ardanuç Belediyesi | Artvin | İlçe | 0 |  |  |
| 155 | `diyadin-belediyesi` | Diyadin Belediyesi | Ağrı | İlçe | 0 |  |  |
| 156 | `dogubayazit-belediyesi` | Doğubayazıt Belediyesi | Ağrı | İlçe | 0 |  |  |
| 157 | `eleskirt-belediyesi` | Eleşkirt Belediyesi | Ağrı | İlçe | 0 |  |  |
| 158 | `taslicay-belediyesi` | Taşlıçay Belediyesi | Ağrı | İlçe | 0 |  |  |
| 159 | `tutak-belediyesi` | Tutak Belediyesi | Ağrı | İlçe | 0 |  |  |
| 160 | `dursunbey-belediyesi` | Dursunbey Belediyesi | Balıkesir | İlçe | 0 |  |  |
| 161 | `marmara-belediyesi` | Marmara Belediyesi | Balıkesir | İlçe | 0 |  |  |
| 162 | `savastepe-belediyesi` | Savaştepe Belediyesi | Balıkesir | İlçe | 0 |  |  |
| 163 | `besiri-belediyesi` | Beşiri Belediyesi | Batman | İlçe | 0 |  |  |
| 164 | `hasankeyf-belediyesi` | Hasankeyf Belediyesi | Batman | İlçe | 0 |  |  |
| 165 | `kozluk-belediyesi` | Kozluk Belediyesi | Batman | İlçe | 0 |  |  |
| 166 | `sason-belediyesi` | Sason Belediyesi | Batman | İlçe | 0 |  |  |
| 167 | `demirozu-belediyesi` | Demirözü Belediyesi | Bayburt | İlçe | 0 |  |  |
| 168 | `osmaneli-belediyesi` | Osmaneli Belediyesi | Bilecik | İlçe | 0 |  |  |
| 169 | `bilecik-yenipazar-belediyesi` | Yenipazar Belediyesi | Bilecik | İlçe | 0 |  |  |
| 170 | `inhisar-belediyesi` | İnhisar Belediyesi | Bilecik | İlçe | 0 |  |  |
| 171 | `adakli-belediyesi` | Adaklı Belediyesi | Bingöl | İlçe | 0 |  |  |
| 172 | `genc-belediyesi` | Genç Belediyesi | Bingöl | İlçe | 0 |  |  |
| 173 | `karliova-belediyesi` | Karlıova Belediyesi | Bingöl | İlçe | 0 |  |  |
| 174 | `kigi-belediyesi` | Kiğı Belediyesi | Bingöl | İlçe | 0 |  |  |
| 175 | `yedisu-belediyesi` | Yedisu Belediyesi | Bingöl | İlçe | 0 |  |  |
| 176 | `adilcevaz-belediyesi` | Adilcevaz Belediyesi | Bitlis | İlçe | 0 |  |  |
| 177 | `ahlat-belediyesi` | Ahlat Belediyesi | Bitlis | İlçe | 0 |  |  |
| 178 | `hizan-belediyesi` | Hizan Belediyesi | Bitlis | İlçe | 0 |  |  |
| 179 | `mutki-belediyesi` | Mutki Belediyesi | Bitlis | İlçe | 0 |  |  |
| 180 | `dortdivan-belediyesi` | Dörtdivan Belediyesi | Bolu | İlçe | 0 |  |  |
| 181 | `seben-belediyesi` | Seben Belediyesi | Bolu | İlçe | 0 |  |  |
| 182 | `burdur-altinyayla-belediyesi` | Altınyayla Belediyesi | Burdur | İlçe | 0 |  |  |
| 183 | `burdur-kemer-belediyesi` | Kemer Belediyesi | Burdur | İlçe | 0 |  |  |
| 184 | `yesilova-belediyesi` | Yeşilova Belediyesi | Burdur | İlçe | 0 |  |  |
| 185 | `celtikci-belediyesi` | Çeltikçi Belediyesi | Burdur | İlçe | 0 |  |  |
| 186 | `buyukorhan-belediyesi` | Büyükorhan Belediyesi | Bursa | İlçe | 0 | https://www.buyukorhan.bel.tr/ | Ana sayfada fotoğrafın altında buton şeklinde |
| 187 | `harmancik-belediyesi` | Harmancık Belediyesi | Bursa | İlçe | 0 | `null` |  |
| 188 | `orhaneli-belediyesi` | Orhaneli Belediyesi | Bursa | İlçe | 0 | https://orhaneli.bel.tr/ | E-belediye butonu var altında 2 seçenek çıkıyor |
| 189 | `babadag-belediyesi` | Babadağ Belediyesi | Denizli | İlçe | 0 |  |  |
| 190 | `baklan-belediyesi` | Baklan Belediyesi | Denizli | İlçe | 0 |  |  |
| 191 | `bekilli-belediyesi` | Bekilli Belediyesi | Denizli | İlçe | 0 |  |  |
| 192 | `buldan-belediyesi` | Buldan Belediyesi | Denizli | İlçe | 0 |  |  |
| 193 | `guney-belediyesi` | Güney Belediyesi | Denizli | İlçe | 0 |  |  |
| 194 | `ergani-belediyesi` | Ergani Belediyesi | Diyarbakır | İlçe | 0 |  |  |
| 195 | `egil-belediyesi` | Eğil Belediyesi | Diyarbakır | İlçe | 0 |  |  |
| 196 | `hazro-belediyesi` | Hazro Belediyesi | Diyarbakır | İlçe | 0 |  |  |
| 197 | `lice-belediyesi` | Lice Belediyesi | Diyarbakır | İlçe | 0 |  |  |
| 198 | `silvan-belediyesi` | Silvan Belediyesi | Diyarbakır | İlçe | 0 |  |  |
| 199 | `cermik-belediyesi` | Çermik Belediyesi | Diyarbakır | İlçe | 0 |  |  |
| 200 | `cungus-belediyesi` | Çüngüş Belediyesi | Diyarbakır | İlçe | 0 |  |  |
| 201 | `suloglu-belediyesi` | Süloğlu Belediyesi | Edirne | İlçe | 0 |  |  |
| 202 | `alacakaya-belediyesi` | Alacakaya Belediyesi | Elazığ | İlçe | 0 |  |  |
| 203 | `aricak-belediyesi` | Arıcak Belediyesi | Elazığ | İlçe | 0 |  |  |
| 204 | `karakocan-belediyesi` | Karakoçan Belediyesi | Elazığ | İlçe | 0 |  |  |
| 205 | `keban-belediyesi` | Keban Belediyesi | Elazığ | İlçe | 0 |  |  |
| 206 | `kovancilar-belediyesi` | Kovancılar Belediyesi | Elazığ | İlçe | 0 |  |  |
| 207 | `sivrice-belediyesi` | Sivrice Belediyesi | Elazığ | İlçe | 0 |  |  |
| 208 | `kemah-belediyesi` | Kemah Belediyesi | Erzincan | İlçe | 0 |  |  |
| 209 | `tercan-belediyesi` | Tercan Belediyesi | Erzincan | İlçe | 0 |  |  |
| 210 | `ilic-belediyesi` | İliç Belediyesi | Erzincan | İlçe | 0 |  |  |
| 211 | `horasan-belediyesi` | Horasan Belediyesi | Erzurum | İlçe | 0 |  |  |
| 212 | `hinis-belediyesi` | Hınıs Belediyesi | Erzurum | İlçe | 0 |  |  |
| 213 | `karayazi-belediyesi` | Karayazı Belediyesi | Erzurum | İlçe | 0 |  |  |
| 214 | `karacoban-belediyesi` | Karaçoban Belediyesi | Erzurum | İlçe | 0 |  |  |
| 215 | `koprukoy-belediyesi` | Köprüköy Belediyesi | Erzurum | İlçe | 0 |  |  |
| 216 | `narman-belediyesi` | Narman Belediyesi | Erzurum | İlçe | 0 |  |  |
| 217 | `olur-belediyesi` | Olur Belediyesi | Erzurum | İlçe | 0 |  |  |
| 218 | `pasinler-belediyesi` | Pasinler Belediyesi | Erzurum | İlçe | 0 |  |  |
| 219 | `pazaryolu-belediyesi` | Pazaryolu Belediyesi | Erzurum | İlçe | 0 |  |  |
| 220 | `tekman-belediyesi` | Tekman Belediyesi | Erzurum | İlçe | 0 |  |  |
| 221 | `cat-belediyesi` | Çat Belediyesi | Erzurum | İlçe | 0 |  |  |
| 222 | `gunyuzu-belediyesi` | Günyüzü Belediyesi | Eskişehir | İlçe | 0 |  |  |
| 223 | `han-belediyesi` | Han Belediyesi | Eskişehir | İlçe | 0 |  |  |
| 224 | `mihalgazi-belediyesi` | Mihalgazi Belediyesi | Eskişehir | İlçe | 0 |  |  |
| 225 | `inonu-belediyesi` | İnönü Belediyesi | Eskişehir | İlçe | 0 |  |  |
| 226 | `araban-belediyesi` | Araban Belediyesi | Gaziantep | İlçe | 0 |  |  |
| 227 | `karkamis-belediyesi` | Karkamış Belediyesi | Gaziantep | İlçe | 0 |  |  |
| 228 | `dereli-belediyesi` | Dereli Belediyesi | Giresun | İlçe | 0 |  |  |
| 229 | `espiye-belediyesi` | Espiye Belediyesi | Giresun | İlçe | 0 |  |  |
| 230 | `eynesil-belediyesi` | Eynesil Belediyesi | Giresun | İlçe | 0 |  |  |
| 231 | `guce-belediyesi` | Güce Belediyesi | Giresun | İlçe | 0 |  |  |
| 232 | `tirebolu-belediyesi` | Tirebolu Belediyesi | Giresun | İlçe | 0 |  |  |
| 233 | `yaglidere-belediyesi` | Yağlıdere Belediyesi | Giresun | İlçe | 0 |  |  |
| 234 | `camoluk-belediyesi` | Çamoluk Belediyesi | Giresun | İlçe | 0 |  |  |
| 235 | `kose-belediyesi` | Köse Belediyesi | Gümüşhane | İlçe | 0 |  |  |
| 236 | `cukurca-belediyesi` | Çukurca Belediyesi | Hakkari | İlçe | 0 |  |  |
| 237 | `isparta-aksu-belediyesi` | Aksu Belediyesi | Isparta | İlçe | 0 |  |  |
| 238 | `atabey-belediyesi` | Atabey Belediyesi | Isparta | İlçe | 0 |  |  |
| 239 | `gelendost-belediyesi` | Gelendost Belediyesi | Isparta | İlçe | 0 |  |  |
| 240 | `keciborlu-belediyesi` | Keçiborlu Belediyesi | Isparta | İlçe | 0 |  |  |
| 241 | `senirkent-belediyesi` | Senirkent Belediyesi | Isparta | İlçe | 0 |  |  |
| 242 | `sutculer-belediyesi` | Sütçüler Belediyesi | Isparta | İlçe | 0 |  |  |
| 243 | `yenisarbademli-belediyesi` | Yenişarbademli Belediyesi | Isparta | İlçe | 0 |  |  |
| 244 | `aralik-belediyesi` | Aralık Belediyesi | Iğdır | İlçe | 0 |  |  |
| 245 | `karakoyunlu-belediyesi` | Karakoyunlu Belediyesi | Iğdır | İlçe | 0 |  |  |
| 246 | `tuzluca-belediyesi` | Tuzluca Belediyesi | Iğdır | İlçe | 0 |  |  |
| 247 | `ekinozu-belediyesi` | Ekinözü Belediyesi | Kahramanmaraş | İlçe | 0 |  |  |
| 248 | `eflani-belediyesi` | Eflani Belediyesi | Karabük | İlçe | 0 |  |  |
| 249 | `akyaka-belediyesi` | Akyaka Belediyesi | Kars | İlçe | 0 |  |  |
| 250 | `arpacay-belediyesi` | Arpaçay Belediyesi | Kars | İlçe | 0 |  |  |
| 251 | `digor-belediyesi` | Digor Belediyesi | Kars | İlçe | 0 |  |  |
| 252 | `selim-belediyesi` | Selim Belediyesi | Kars | İlçe | 0 |  |  |
| 253 | `susuz-belediyesi` | Susuz Belediyesi | Kars | İlçe | 0 |  |  |
| 254 | `daday-belediyesi` | Daday Belediyesi | Kastamonu | İlçe | 0 |  |  |
| 255 | `doganyurt-belediyesi` | Doğanyurt Belediyesi | Kastamonu | İlçe | 0 |  |  |
| 256 | `seydiler-belediyesi` | Seydiler Belediyesi | Kastamonu | İlçe | 0 |  |  |
| 257 | `taskopru-belediyesi` | Taşköprü Belediyesi | Kastamonu | İlçe | 0 |  |  |
| 258 | `ihsangazi-belediyesi` | İhsangazi Belediyesi | Kastamonu | İlçe | 0 |  |  |
| 259 | `senpazar-belediyesi` | Şenpazar Belediyesi | Kastamonu | İlçe | 0 |  |  |
| 260 | `felahiye-belediyesi` | Felahiye Belediyesi | Kayseri | İlçe | 0 |  |  |
| 261 | `kayseri-pinarbasi-belediyesi` | Pınarbaşı Belediyesi | Kayseri | İlçe | 0 |  |  |
| 262 | `sariz-belediyesi` | Sarız Belediyesi | Kayseri | İlçe | 0 |  |  |
| 263 | `ozvatan-belediyesi` | Özvatan Belediyesi | Kayseri | İlçe | 0 |  |  |
| 264 | `elbeyli-belediyesi` | Elbeyli Belediyesi | Kilis | İlçe | 0 |  |  |
| 265 | `polateli-belediyesi` | Polateli Belediyesi | Kilis | İlçe | 0 |  |  |
| 266 | `ahirli-belediyesi` | Ahırlı Belediyesi | Konya | İlçe | 0 |  |  |
| 267 | `guneysinir-belediyesi` | Güneysınır Belediyesi | Konya | İlçe | 0 |  |  |
| 268 | `taskent-belediyesi` | Taşkent Belediyesi | Konya | İlçe | 0 |  |  |
| 269 | `yalihuyuk-belediyesi` | Yalıhüyük Belediyesi | Konya | İlçe | 0 |  |  |
| 270 | `aslanapa-belediyesi` | Aslanapa Belediyesi | Kütahya | İlçe | 0 |  |  |
| 271 | `dumlupinar-belediyesi` | Dumlupınar Belediyesi | Kütahya | İlçe | 0 |  |  |
| 272 | `emet-belediyesi` | Emet Belediyesi | Kütahya | İlçe | 0 |  |  |
| 273 | `pazarlar-belediyesi` | Pazarlar Belediyesi | Kütahya | İlçe | 0 |  |  |
| 274 | `cavdarhisar-belediyesi` | Çavdarhisar Belediyesi | Kütahya | İlçe | 0 |  |  |
| 275 | `saphane-belediyesi` | Şaphane Belediyesi | Kütahya | İlçe | 0 |  |  |
| 276 | `babaeski-belediyesi` | Babaeski Belediyesi | Kırklareli | İlçe | 0 |  |  |
| 277 | `kofcaz-belediyesi` | Kofçaz Belediyesi | Kırklareli | İlçe | 0 |  |  |
| 278 | `bahsili-belediyesi` | Bahşılı Belediyesi | Kırıkkale | İlçe | 0 |  |  |
| 279 | `baliseyh-belediyesi` | Balışeyh Belediyesi | Kırıkkale | İlçe | 0 |  |  |
| 280 | `karakecili-belediyesi` | Karakeçili Belediyesi | Kırıkkale | İlçe | 0 |  |  |
| 281 | `sulakyurt-belediyesi` | Sulakyurt Belediyesi | Kırıkkale | İlçe | 0 |  |  |
| 282 | `celebi-belediyesi` | Çelebi Belediyesi | Kırıkkale | İlçe | 0 |  |  |
| 283 | `akpinar-belediyesi` | Akpınar Belediyesi | Kırşehir | İlçe | 0 |  |  |
| 284 | `akcakent-belediyesi` | Akçakent Belediyesi | Kırşehir | İlçe | 0 |  |  |
| 285 | `boztepe-belediyesi` | Boztepe Belediyesi | Kırşehir | İlçe | 0 |  |  |
| 286 | `doganyol-belediyesi` | Doğanyol Belediyesi | Malatya | İlçe | 0 |  |  |
| 287 | `hekimhan-belediyesi` | Hekimhan Belediyesi | Malatya | İlçe | 0 |  |  |
| 288 | `kuluncak-belediyesi` | Kuluncak Belediyesi | Malatya | İlçe | 0 |  |  |
| 289 | `yazihan-belediyesi` | Yazıhan Belediyesi | Malatya | İlçe | 0 |  |  |
| 290 | `manisa-koprubasi-belediyesi` | Köprübaşı Belediyesi | Manisa | İlçe | 0 |  |  |
| 291 | `derik-belediyesi` | Derik Belediyesi | Mardin | İlçe | 0 |  |  |
| 292 | `mazidagi-belediyesi` | Mazıdağı Belediyesi | Mardin | İlçe | 0 |  |  |
| 293 | `savur-belediyesi` | Savur Belediyesi | Mardin | İlçe | 0 |  |  |
| 294 | `kavaklidere-belediyesi` | Kavaklıdere Belediyesi | Muğla | İlçe | 0 |  |  |
| 295 | `acigol-belediyesi` | Acıgöl Belediyesi | Nevşehir | İlçe | 0 |  |  |
| 296 | `gulsehir-belediyesi` | Gülşehir Belediyesi | Nevşehir | İlçe | 0 |  |  |
| 297 | `hacibektas-belediyesi` | Hacıbektaş Belediyesi | Nevşehir | İlçe | 0 |  |  |
| 298 | `bor-belediyesi` | Bor Belediyesi | Niğde | İlçe | 0 |  |  |
| 299 | `ciftlik-belediyesi` | Çiftlik Belediyesi | Niğde | İlçe | 0 |  |  |
| 300 | `akkus-belediyesi` | Akkuş Belediyesi | Ordu | İlçe | 0 |  |  |
| 301 | `kabaduz-belediyesi` | Kabadüz Belediyesi | Ordu | İlçe | 0 |  |  |
| 302 | `kabatas-belediyesi` | Kabataş Belediyesi | Ordu | İlçe | 0 |  |  |
| 303 | `ordu-ulubey-belediyesi` | Ulubey Belediyesi | Ordu | İlçe | 0 |  |  |
| 304 | `catalpinar-belediyesi` | Çatalpınar Belediyesi | Ordu | İlçe | 0 |  |  |
| 305 | `caybasi-belediyesi` | Çaybaşı Belediyesi | Ordu | İlçe | 0 |  |  |
| 306 | `hasanbeyli-belediyesi` | Hasanbeyli Belediyesi | Osmaniye | İlçe | 0 |  |  |
| 307 | `sumbas-belediyesi` | Sumbas Belediyesi | Osmaniye | İlçe | 0 |  |  |
| 308 | `rize-pazar-belediyesi` | Pazar Belediyesi | Rize | İlçe | 0 |  |  |
| 309 | `iyidere-belediyesi` | İyidere Belediyesi | Rize | İlçe | 0 |  |  |
| 310 | `karapurcek-belediyesi` | Karapürçek Belediyesi | Sakarya | İlçe | 0 |  |  |
| 311 | `tarakli-belediyesi` | Taraklı Belediyesi | Sakarya | İlçe | 0 |  |  |
| 312 | `alacam-belediyesi` | Alaçam Belediyesi | Samsun | İlçe | 0 |  |  |
| 313 | `asarcik-belediyesi` | Asarcık Belediyesi | Samsun | İlçe | 0 |  |  |
| 314 | `ondokuzmayis-belediyesi` | Ondokuzmayıs Belediyesi | Samsun | İlçe | 0 |  |  |
| 315 | `pervari-belediyesi` | Pervari Belediyesi | Siirt | İlçe | 0 |  |  |
| 316 | `sirvan-belediyesi` | Şirvan Belediyesi | Siirt | İlçe | 0 |  |  |
| 317 | `akincilar-belediyesi` | Akıncılar Belediyesi | Sivas | İlçe | 0 |  |  |
| 318 | `dogansar-belediyesi` | Doğanşar Belediyesi | Sivas | İlçe | 0 |  |  |
| 319 | `hafik-belediyesi` | Hafik Belediyesi | Sivas | İlçe | 0 |  |  |
| 320 | `koyulhisar-belediyesi` | Koyulhisar Belediyesi | Sivas | İlçe | 0 |  |  |
| 321 | `susehri-belediyesi` | Suşehri Belediyesi | Sivas | İlçe | 0 |  |  |
| 322 | `ulas-belediyesi` | Ulaş Belediyesi | Sivas | İlçe | 0 |  |  |
| 323 | `imranli-belediyesi` | İmranlı Belediyesi | Sivas | İlçe | 0 |  |  |
| 324 | `hayrabolu-belediyesi` | Hayrabolu Belediyesi | Tekirdağ | İlçe | 0 |  |  |
| 325 | `tekirdag-saray-belediyesi` | Saray Belediyesi | Tekirdağ | İlçe | 0 |  |  |
| 326 | `artova-belediyesi` | Artova Belediyesi | Tokat | İlçe | 0 |  |  |
| 327 | `tokat-pazar-belediyesi` | Pazar Belediyesi | Tokat | İlçe | 0 |  |  |
| 328 | `resadiye-belediyesi` | Reşadiye Belediyesi | Tokat | İlçe | 0 |  |  |
| 329 | `tokat-yesilyurt-belediyesi` | Yeşilyurt Belediyesi | Tokat | İlçe | 0 |  |  |
| 330 | `zile-belediyesi` | Zile Belediyesi | Tokat | İlçe | 0 |  |  |
| 331 | `dernekpazari-belediyesi` | Dernekpazarı Belediyesi | Trabzon | İlçe | 0 |  |  |
| 332 | `trabzon-koprubasi-belediyesi` | Köprübaşı Belediyesi | Trabzon | İlçe | 0 |  |  |
| 333 | `surmene-belediyesi` | Sürmene Belediyesi | Trabzon | İlçe | 0 |  |  |
| 334 | `hozat-belediyesi` | Hozat Belediyesi | Tunceli | İlçe | 0 |  |  |
| 335 | `mazgirt-belediyesi` | Mazgirt Belediyesi | Tunceli | İlçe | 0 |  |  |
| 336 | `nazimiye-belediyesi` | Nazımiye Belediyesi | Tunceli | İlçe | 0 |  |  |
| 337 | `tunceli-ovacik-belediyesi` | Ovacık Belediyesi | Tunceli | İlçe | 0 |  |  |
| 338 | `cemisgezek-belediyesi` | Çemişgezek Belediyesi | Tunceli | İlçe | 0 |  |  |
| 339 | `banaz-belediyesi` | Banaz Belediyesi | Uşak | İlçe | 0 |  |  |
| 340 | `karahalli-belediyesi` | Karahallı Belediyesi | Uşak | İlçe | 0 |  |  |
| 341 | `bahcesaray-belediyesi` | Bahçesaray Belediyesi | Van | İlçe | 0 |  |  |
| 342 | `baskale-belediyesi` | Başkale Belediyesi | Van | İlçe | 0 |  |  |
| 343 | `van-edremit-belediyesi` | Edremit Belediyesi | Van | İlçe | 0 |  |  |
| 344 | `gurpinar-belediyesi` | Gürpınar Belediyesi | Van | İlçe | 0 |  |  |
| 345 | `caldiran-belediyesi` | Çaldıran Belediyesi | Van | İlçe | 0 |  |  |
| 346 | `catak-belediyesi` | Çatak Belediyesi | Van | İlçe | 0 |  |  |
| 347 | `termal-belediyesi` | Termal Belediyesi | Yalova | İlçe | 0 |  |  |
| 348 | `kadisehri-belediyesi` | Kadışehri Belediyesi | Yozgat | İlçe | 0 |  |  |
| 349 | `yenifakili-belediyesi` | Yenifakılı Belediyesi | Yozgat | İlçe | 0 |  |  |
| 350 | `candir-belediyesi` | Çandır Belediyesi | Yozgat | İlçe | 0 |  |  |
| 351 | `cekerek-belediyesi` | Çekerek Belediyesi | Yozgat | İlçe | 0 |  |  |
| 352 | `sefaatli-belediyesi` | Şefaatli Belediyesi | Yozgat | İlçe | 0 |  |  |
| 353 | `kozlu-belediyesi` | Kozlu Belediyesi | Zonguldak | İlçe | 0 |  |  |
| 354 | `canakkale-yenice-belediyesi` | Yenice Belediyesi | Çanakkale | İlçe | 0 |  |  |
| 355 | `bayramoren-belediyesi` | Bayramören Belediyesi | Çankırı | İlçe | 0 |  |  |
| 356 | `eldivan-belediyesi` | Eldivan Belediyesi | Çankırı | İlçe | 0 |  |  |
| 357 | `kizilirmak-belediyesi` | Kızılırmak Belediyesi | Çankırı | İlçe | 0 |  |  |
| 358 | `orta-belediyesi` | Orta Belediyesi | Çankırı | İlçe | 0 |  |  |
| 359 | `yaprakli-belediyesi` | Yapraklı Belediyesi | Çankırı | İlçe | 0 |  |  |
| 360 | `sabanozu-belediyesi` | Şabanözü Belediyesi | Çankırı | İlçe | 0 |  |  |
| 361 | `bogazkale-belediyesi` | Boğazkale Belediyesi | Çorum | İlçe | 0 |  |  |
| 362 | `corum-ortakoy-belediyesi` | Ortaköy Belediyesi | Çorum | İlçe | 0 |  |  |
| 363 | `oguzlar-belediyesi` | Oğuzlar Belediyesi | Çorum | İlçe | 0 |  |  |
| 364 | `akcakale-belediyesi` | Akçakale Belediyesi | Şanlıurfa | İlçe | 0 | https://www.akcakale.bel.tr/hizmetler | Hizmetlerimiz altında |
| 365 | `hilvan-belediyesi` | Hilvan Belediyesi | Şanlıurfa | İlçe | 0 |  |  |
| 366 | `siverek-belediyesi` | Siverek Belediyesi | Şanlıurfa | İlçe | 0 |  |  |
| 367 | `suruc-belediyesi` | Suruç Belediyesi | Şanlıurfa | İlçe | 0 |  |  |
| 368 | `silopi-belediyesi` | Silopi Belediyesi | Şırnak | İlçe | 0 |  |  |
| 369 | `uludere-belediyesi` | Uludere Belediyesi | Şırnak | İlçe | 0 |  |  |
| 370 | `idil-belediyesi` | İdil Belediyesi | Şırnak | İlçe | 0 |  |  |
| 371 | `adiyaman-akincilar-belediyesi` | Akıncılar Belediyesi | Adıyaman | Belde | 0 |  |  |
| 372 | `bolukyayla-belediyesi` | Bölükyayla Belediyesi | Adıyaman | Belde | 0 |  |  |
| 373 | `harmanli-belediyesi` | Harmanlı Belediyesi | Adıyaman | Belde | 0 |  |  |
| 374 | `kesmetepe-belediyesi` | Kesmetepe Belediyesi | Adıyaman | Belde | 0 |  |  |
| 375 | `koseceli-belediyesi` | Köseceli Belediyesi | Adıyaman | Belde | 0 |  |  |
| 376 | `suvarli-belediyesi` | Suvarlı Belediyesi | Adıyaman | Belde | 0 |  |  |
| 377 | `yaylakonak-belediyesi` | Yaylakonak Belediyesi | Adıyaman | Belde | 0 |  |  |
| 378 | `cakirhuyuk-belediyesi` | Çakırhüyük Belediyesi | Adıyaman | Belde | 0 |  |  |
| 379 | `inlice-belediyesi` | İnlice Belediyesi | Adıyaman | Belde | 0 |  |  |
| 380 | `ahmetpasa-belediyesi` | Ahmetpaşa Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 381 | `akharim-belediyesi` | Akharım Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 382 | `afyonkarahisar-akoren-belediyesi` | Akören Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 383 | `beyyazi-belediyesi` | Beyyazı Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 384 | `derecine-belediyesi` | Dereçine Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 385 | `disli-belediyesi` | Dişli Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 386 | `doger-belediyesi` | Döğer Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 387 | `duzagac-belediyesi` | Düzağaç Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 388 | `fethibey-belediyesi` | Fethibey Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 389 | `gazligol-belediyesi` | Gazlıgöl Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 390 | `gebeceler-belediyesi` | Gebeceler Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 391 | `gomu-belediyesi` | Gömü Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 392 | `afyonkarahisar-guney-belediyesi` | Güney Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 393 | `isiklar-belediyesi` | Işıklar Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 394 | `karaadilli-belediyesi` | Karaadilli Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 395 | `karamikkaracaoren-belediyesi` | Karamıkkaracaören Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 396 | `kayihan-belediyesi` | Kayıhan Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 397 | `kocatepe-belediyesi` | Kocatepe Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 398 | `kocaoz-belediyesi` | Kocaöz Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 399 | `kucukhuyuk-belediyesi` | Küçükhüyük Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 400 | `kirka-belediyesi` | Kırka Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 401 | `nuribey-belediyesi` | Nuribey Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 402 | `pazaragac-belediyesi` | Pazarağaç Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 403 | `salar-belediyesi` | Salar Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 404 | `afyonkarahisar-seydiler-belediyesi` | Seydiler Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 405 | `afyonkarahisar-susuz-belediyesi` | Susuz Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 406 | `sulumenli-belediyesi` | Sülümenli Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 407 | `sulun-belediyesi` | Sülün Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 408 | `tatarli-belediyesi` | Tatarlı Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 409 | `yesilciftlik-belediyesi` | Yeşilçiftlik Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 410 | `cayirbag-belediyesi` | Çayırbağ Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 411 | `ozburun-belediyesi` | Özburun Belediyesi | Afyonkarahisar | Belde | 0 |  |  |
| 412 | `baglikaya-belediyesi` | Bağlıkaya Belediyesi | Aksaray | Belde | 0 |  |  |
| 413 | `gulpinar-belediyesi` | Gülpınar Belediyesi | Aksaray | Belde | 0 |  |  |
| 414 | `helvadere-belediyesi` | Helvadere Belediyesi | Aksaray | Belde | 0 |  |  |
| 415 | `ihlara-belediyesi` | Ihlara Belediyesi | Aksaray | Belde | 0 |  |  |
| 416 | `saratli-belediyesi` | Saratlı Belediyesi | Aksaray | Belde | 0 |  |  |
| 417 | `saglik-belediyesi` | Sağlık Belediyesi | Aksaray | Belde | 0 |  |  |
| 418 | `selime-belediyesi` | Selime Belediyesi | Aksaray | Belde | 0 |  |  |
| 419 | `taspinar-belediyesi` | Taşpınar Belediyesi | Aksaray | Belde | 0 |  |  |
| 420 | `topakkaya-belediyesi` | Topakkaya Belediyesi | Aksaray | Belde | 0 |  |  |
| 421 | `aksaray-yenikent-belediyesi` | Yenikent Belediyesi | Aksaray | Belde | 0 |  |  |
| 422 | `aksaray-yesilova-belediyesi` | Yeşilova Belediyesi | Aksaray | Belde | 0 |  |  |
| 423 | `yesiltepe-belediyesi` | Yeşiltepe Belediyesi | Aksaray | Belde | 0 |  |  |
| 424 | `koprulu-belediyesi` | Köprülü Belediyesi | Ardahan | Belde | 0 |  |  |
| 425 | `dedeli-belediyesi` | Dedeli Belediyesi | Ağrı | Belde | 0 |  |  |
| 426 | `tahir-belediyesi` | Tahir Belediyesi | Ağrı | Belde | 0 |  |  |
| 427 | `yayladuzu-belediyesi` | Yayladüzü Belediyesi | Ağrı | Belde | 0 |  |  |
| 428 | `yucekapi-belediyesi` | Yücekapı Belediyesi | Ağrı | Belde | 0 |  |  |
| 429 | `abdipasa-belediyesi` | Abdipaşa Belediyesi | Bartın | Belde | 0 |  |  |
| 430 | `bartin-kumluca-belediyesi` | Kumluca Belediyesi | Bartın | Belde | 0 |  |  |
| 431 | `balpinar-belediyesi` | Balpınar Belediyesi | Batman | Belde | 0 |  |  |
| 432 | `bekirhan-belediyesi` | Bekirhan Belediyesi | Batman | Belde | 0 |  |  |
| 433 | `batman-kayapinar-belediyesi` | Kayapınar Belediyesi | Batman | Belde | 0 |  |  |
| 434 | `yucebag-belediyesi` | Yücebağ Belediyesi | Batman | Belde | 0 |  |  |
| 435 | `ikikopru-belediyesi` | İkiköprü Belediyesi | Batman | Belde | 0 |  |  |
| 436 | `arpali-belediyesi` | Arpalı Belediyesi | Bayburt | Belde | 0 |  |  |
| 437 | `bilecik-dodurga-belediyesi` | Dodurga Belediyesi | Bilecik | Belde | 0 |  |  |
| 438 | `arakonak-belediyesi` | Arakonak Belediyesi | Bingöl | Belde | 0 |  |  |
| 439 | `ilicalar-belediyesi` | Ilıcalar Belediyesi | Bingöl | Belde | 0 |  |  |
| 440 | `aydinlar-belediyesi` | Aydınlar Belediyesi | Bitlis | Belde | 0 |  |  |
| 441 | `bitlis-golbasi-belediyesi` | Gölbaşı Belediyesi | Bitlis | Belde | 0 |  |  |
| 442 | `gunkiri-belediyesi` | Günkırı Belediyesi | Bitlis | Belde | 0 |  |  |
| 443 | `ovakisla-belediyesi` | Ovakışla Belediyesi | Bitlis | Belde | 0 |  |  |
| 444 | `gokcesu-belediyesi` | Gökçesu Belediyesi | Bolu | Belde | 0 |  |  |
| 445 | `bolu-karacasu-belediyesi` | Karacasu Belediyesi | Bolu | Belde | 0 |  |  |
| 446 | `taskesti-belediyesi` | Taşkesti Belediyesi | Bolu | Belde | 0 |  |  |
| 447 | `kocaaliler-belediyesi` | Kocaaliler Belediyesi | Burdur | Belde | 0 |  |  |
| 448 | `yusufca-belediyesi` | Yusufça Belediyesi | Burdur | Belde | 0 |  |  |
| 449 | `edirne-begendik-belediyesi` | Beğendik Belediyesi | Edirne | Belde | 0 |  |  |
| 450 | `esetce-belediyesi` | Esetçe Belediyesi | Edirne | Belde | 0 |  |  |
| 451 | `kuplu-belediyesi` | Küplü Belediyesi | Edirne | Belde | 0 |  |  |
| 452 | `edirne-subasi-belediyesi` | Subaşı Belediyesi | Edirne | Belde | 0 |  |  |
| 453 | `yenikarpuzlu-belediyesi` | Yenikarpuzlu Belediyesi | Edirne | Belde | 0 |  |  |
| 454 | `akcakiraz-belediyesi` | Akçakiraz Belediyesi | Elazığ | Belde | 0 |  |  |
| 455 | `beyhan-belediyesi` | Beyhan Belediyesi | Elazığ | Belde | 0 |  |  |
| 456 | `bukardi-belediyesi` | Bükardı Belediyesi | Elazığ | Belde | 0 |  |  |
| 457 | `erimli-belediyesi` | Erimli Belediyesi | Elazığ | Belde | 0 |  |  |
| 458 | `mollakendi-belediyesi` | Mollakendi Belediyesi | Elazığ | Belde | 0 |  |  |
| 459 | `sarican-belediyesi` | Sarıcan Belediyesi | Elazığ | Belde | 0 |  |  |
| 460 | `yurtbasi-belediyesi` | Yurtbaşı Belediyesi | Elazığ | Belde | 0 |  |  |
| 461 | `ucocak-belediyesi` | Üçocak Belediyesi | Elazığ | Belde | 0 |  |  |
| 462 | `kargin-belediyesi` | Kargın Belediyesi | Erzincan | Belde | 0 |  |  |
| 463 | `mercan-belediyesi` | Mercan Belediyesi | Erzincan | Belde | 0 |  |  |
| 464 | `mollakoy-belediyesi` | Mollaköy Belediyesi | Erzincan | Belde | 0 |  |  |
| 465 | `yaylabasi-belediyesi` | Yaylabaşı Belediyesi | Erzincan | Belde | 0 |  |  |
| 466 | `cadirkaya-belediyesi` | Çadırkaya Belediyesi | Erzincan | Belde | 0 |  |  |
| 467 | `caglayan-belediyesi` | Çağlayan Belediyesi | Erzincan | Belde | 0 |  |  |
| 468 | `duroglu-belediyesi` | Duroğlu Belediyesi | Giresun | Belde | 0 |  |  |
| 469 | `sogukpinar-belediyesi` | Soğukpınar Belediyesi | Giresun | Belde | 0 |  |  |
| 470 | `cavuslu-belediyesi` | Çavuşlu Belediyesi | Giresun | Belde | 0 |  |  |
| 471 | `oren-belediyesi` | Ören Belediyesi | Giresun | Belde | 0 |  |  |
| 472 | `uctepe-belediyesi` | Üçtepe Belediyesi | Giresun | Belde | 0 |  |  |
| 473 | `yesilbuk-belediyesi` | Yeşilbük Belediyesi | Gümüşhane | Belde | 0 |  |  |
| 474 | `obektas-belediyesi` | Öbektaş Belediyesi | Gümüşhane | Belde | 0 |  |  |
| 475 | `unlupinar-belediyesi` | Ünlüpınar Belediyesi | Gümüşhane | Belde | 0 |  |  |
| 476 | `buyukciftlik-belediyesi` | Büyükçiftlik Belediyesi | Hakkari | Belde | 0 |  |  |
| 477 | `durankaya-belediyesi` | Durankaya Belediyesi | Hakkari | Belde | 0 |  |  |
| 478 | `esendere-belediyesi` | Esendere Belediyesi | Hakkari | Belde | 0 |  |  |
| 479 | `buyukkabaca-belediyesi` | Büyükkabaca Belediyesi | Isparta | Belde | 0 |  |  |
| 480 | `huyuklu-belediyesi` | Hüyüklü Belediyesi | Isparta | Belde | 0 |  |  |
| 481 | `sariidris-belediyesi` | Sarıidris Belediyesi | Isparta | Belde | 0 |  |  |
| 482 | `senir-belediyesi` | Senir Belediyesi | Isparta | Belde | 0 |  |  |
| 483 | `cariksaraylar-belediyesi` | Çarıksaraylar Belediyesi | Isparta | Belde | 0 |  |  |
| 484 | `halfeli-belediyesi` | Halfeli Belediyesi | Iğdır | Belde | 0 |  |  |
| 485 | `hoshaber-belediyesi` | Hoşhaber Belediyesi | Iğdır | Belde | 0 |  |  |
| 486 | `melekli-belediyesi` | Melekli Belediyesi | Iğdır | Belde | 0 |  |  |
| 487 | `yortan-belediyesi` | Yortan Belediyesi | Karabük | Belde | 0 |  |  |
| 488 | `kazanci-belediyesi` | Kazancı Belediyesi | Karaman | Belde | 0 |  |  |
| 489 | `dagpinar-belediyesi` | Dağpınar Belediyesi | Kars | Belde | 0 |  |  |
| 490 | `akdag-belediyesi` | Akdağ Belediyesi | Kütahya | Belde | 0 |  |  |
| 491 | `kutahya-demirci-belediyesi` | Demirci Belediyesi | Kütahya | Belde | 0 |  |  |
| 492 | `gokler-belediyesi` | Gökler Belediyesi | Kütahya | Belde | 0 |  |  |
| 493 | `kutahya-guney-belediyesi` | Güney Belediyesi | Kütahya | Belde | 0 |  |  |
| 494 | `kusu-belediyesi` | Kuşu Belediyesi | Kütahya | Belde | 0 |  |  |
| 495 | `nasa-belediyesi` | Naşa Belediyesi | Kütahya | Belde | 0 |  |  |
| 496 | `seyitomer-belediyesi` | Seyitömer Belediyesi | Kütahya | Belde | 0 |  |  |
| 497 | `tepecik-belediyesi` | Tepecik Belediyesi | Kütahya | Belde | 0 |  |  |
| 498 | `tuncbilek-belediyesi` | Tunçbilek Belediyesi | Kütahya | Belde | 0 |  |  |
| 499 | `citgol-belediyesi` | Çitgöl Belediyesi | Kütahya | Belde | 0 |  |  |
| 500 | `kutahya-cukurca-belediyesi` | Çukurca Belediyesi | Kütahya | Belde | 0 |  |  |
| 501 | `ahmetbey-belediyesi` | Ahmetbey Belediyesi | Kırklareli | Belde | 0 |  |  |
| 502 | `alpullu-belediyesi` | Alpullu Belediyesi | Kırklareli | Belde | 0 |  |  |
| 503 | `buyukmandira-belediyesi` | Büyükmandıra Belediyesi | Kırklareli | Belde | 0 |  |  |
| 504 | `evrensekiz-belediyesi` | Evrensekiz Belediyesi | Kırklareli | Belde | 0 |  |  |
| 505 | `karahalil-belediyesi` | Karahalil Belediyesi | Kırklareli | Belde | 0 |  |  |
| 506 | `kirklareli-kaynarca-belediyesi` | Kaynarca Belediyesi | Kırklareli | Belde | 0 |  |  |
| 507 | `uskup-belediyesi` | Üsküp Belediyesi | Kırklareli | Belde | 0 |  |  |
| 508 | `cerikli-belediyesi` | Çerikli Belediyesi | Kırıkkale | Belde | 0 |  |  |
| 509 | `kurancili-belediyesi` | Kurancılı Belediyesi | Kırşehir | Belde | 0 |  |  |
| 510 | `koseli-belediyesi` | Köseli Belediyesi | Kırşehir | Belde | 0 |  |  |
| 511 | `mus-altinova-belediyesi` | Altınova Belediyesi | Muş | Belde | 0 |  |  |
| 512 | `elmakaya-belediyesi` | Elmakaya Belediyesi | Muş | Belde | 0 |  |  |
| 513 | `karaagacli-belediyesi` | Karaağaçlı Belediyesi | Muş | Belde | 0 |  |  |
| 514 | `konakkuran-belediyesi` | Konakkuran Belediyesi | Muş | Belde | 0 |  |  |
| 515 | `konukbekler-belediyesi` | Konukbekler Belediyesi | Muş | Belde | 0 |  |  |
| 516 | `kirkoy-belediyesi` | Kırköy Belediyesi | Muş | Belde | 0 |  |  |
| 517 | `kizilagac-belediyesi` | Kızılağaç Belediyesi | Muş | Belde | 0 |  |  |
| 518 | `saripinar-belediyesi` | Sarıpınar Belediyesi | Muş | Belde | 0 |  |  |
| 519 | `sungu-belediyesi` | Sungu Belediyesi | Muş | Belde | 0 |  |  |
| 520 | `mus-yesilova-belediyesi` | Yeşilova Belediyesi | Muş | Belde | 0 |  |  |
| 521 | `yoncali-belediyesi` | Yoncalı Belediyesi | Muş | Belde | 0 |  |  |
| 522 | `basdere-belediyesi` | Başdere Belediyesi | Nevşehir | Belde | 0 |  |  |
| 523 | `kalaba-belediyesi` | Kalaba Belediyesi | Nevşehir | Belde | 0 |  |  |
| 524 | `nevsehir-kavak-belediyesi` | Kavak Belediyesi | Nevşehir | Belde | 0 |  |  |
| 525 | `mustafapasa-belediyesi` | Mustafapaşa Belediyesi | Nevşehir | Belde | 0 |  |  |
| 526 | `nar-belediyesi` | Nar Belediyesi | Nevşehir | Belde | 0 |  |  |
| 527 | `nevsehir-ortahisar-belediyesi` | Ortahisar Belediyesi | Nevşehir | Belde | 0 |  |  |
| 528 | `suvermez-belediyesi` | Suvermez Belediyesi | Nevşehir | Belde | 0 |  |  |
| 529 | `nevsehir-turkeli-belediyesi` | Türkeli Belediyesi | Nevşehir | Belde | 0 |  |  |
| 530 | `nevsehir-cat-belediyesi` | Çat Belediyesi | Nevşehir | Belde | 0 |  |  |
| 531 | `ozkonak-belediyesi` | Özkonak Belediyesi | Nevşehir | Belde | 0 |  |  |
| 532 | `aktas-belediyesi` | Aktaş Belediyesi | Niğde | Belde | 0 |  |  |
| 533 | `alay-belediyesi` | Alay Belediyesi | Niğde | Belde | 0 |  |  |
| 534 | `baglama-belediyesi` | Bağlama Belediyesi | Niğde | Belde | 0 |  |  |
| 535 | `bozkoy-belediyesi` | Bozköy Belediyesi | Niğde | Belde | 0 |  |  |
| 536 | `degirmenli-belediyesi` | Değirmenli Belediyesi | Niğde | Belde | 0 |  |  |
| 537 | `divarli-belediyesi` | Divarlı Belediyesi | Niğde | Belde | 0 |  |  |
| 538 | `gumusler-belediyesi` | Gümüşler Belediyesi | Niğde | Belde | 0 |  |  |
| 539 | `haciabdullah-belediyesi` | Hacıabdullah Belediyesi | Niğde | Belde | 0 |  |  |
| 540 | `karakapi-belediyesi` | Karakapı Belediyesi | Niğde | Belde | 0 |  |  |
| 541 | `kemerhisar-belediyesi` | Kemerhisar Belediyesi | Niğde | Belde | 0 |  |  |
| 542 | `kecikalesi-belediyesi` | Keçikalesi Belediyesi | Niğde | Belde | 0 |  |  |
| 543 | `kiledere-belediyesi` | Kiledere Belediyesi | Niğde | Belde | 0 |  |  |
| 544 | `sazlica-belediyesi` | Sazlıca Belediyesi | Niğde | Belde | 0 |  |  |
| 545 | `yildiztepe-belediyesi` | Yıldıztepe Belediyesi | Niğde | Belde | 0 |  |  |
| 546 | `cukurkuyu-belediyesi` | Çukurkuyu Belediyesi | Niğde | Belde | 0 |  |  |
| 547 | `atalan-belediyesi` | Atalan Belediyesi | Osmaniye | Belde | 0 |  |  |
| 548 | `bocekli-belediyesi` | Böcekli Belediyesi | Osmaniye | Belde | 0 |  |  |
| 549 | `cevdetiye-belediyesi` | Cevdetiye Belediyesi | Osmaniye | Belde | 0 |  |  |
| 550 | `salarha-belediyesi` | Salarha Belediyesi | Rize | Belde | 0 |  |  |
| 551 | `tunca-belediyesi` | Tunca Belediyesi | Rize | Belde | 0 |  |  |
| 552 | `siirt-begendik-belediyesi` | Beğendik Belediyesi | Siirt | Belde | 0 |  |  |
| 553 | `gokcebag-belediyesi` | Gökçebağ Belediyesi | Siirt | Belde | 0 |  |  |
| 554 | `kayabaglar-belediyesi` | Kayabağlar Belediyesi | Siirt | Belde | 0 |  |  |
| 555 | `veyselkarani-belediyesi` | Veyselkarani Belediyesi | Siirt | Belde | 0 |  |  |
| 556 | `cemel-belediyesi` | Cemel Belediyesi | Sivas | Belde | 0 |  |  |
| 557 | `guneykaya-belediyesi` | Güneykaya Belediyesi | Sivas | Belde | 0 |  |  |
| 558 | `kalin-belediyesi` | Kalın Belediyesi | Sivas | Belde | 0 |  |  |
| 559 | `sizir-belediyesi` | Sızır Belediyesi | Sivas | Belde | 0 |  |  |
| 560 | `yakupoglan-belediyesi` | Yakupoğlan Belediyesi | Sivas | Belde | 0 |  |  |
| 561 | `yildiz-belediyesi` | Yıldız Belediyesi | Sivas | Belde | 0 |  |  |
| 562 | `cepni-belediyesi` | Çepni Belediyesi | Sivas | Belde | 0 |  |  |
| 563 | `akarcay-gorumlu-belediyesi` | Akarçay Görümlü Belediyesi | Tokat | Belde | 0 |  |  |
| 564 | `atakoy-belediyesi` | Ataköy Belediyesi | Tokat | Belde | 0 |  |  |
| 565 | `bagtasi-belediyesi` | Bağtaşı Belediyesi | Tokat | Belde | 0 |  |  |
| 566 | `bereketli-belediyesi` | Bereketli Belediyesi | Tokat | Belde | 0 |  |  |
| 567 | `bozcali-belediyesi` | Bozçalı Belediyesi | Tokat | Belde | 0 |  |  |
| 568 | `cimitekke-belediyesi` | Cimitekke Belediyesi | Tokat | Belde | 0 |  |  |
| 569 | `demircili-belediyesi` | Demircili Belediyesi | Tokat | Belde | 0 |  |  |
| 570 | `emirseyit-belediyesi` | Emirseyit Belediyesi | Tokat | Belde | 0 |  |  |
| 571 | `gokal-belediyesi` | Gökal Belediyesi | Tokat | Belde | 0 |  |  |
| 572 | `gokceli-belediyesi` | Gökçeli Belediyesi | Tokat | Belde | 0 |  |  |
| 573 | `golgeli-belediyesi` | Gölgeli Belediyesi | Tokat | Belde | 0 |  |  |
| 574 | `guryildiz-belediyesi` | Güryıldız Belediyesi | Tokat | Belde | 0 |  |  |
| 575 | `hasanseyh-belediyesi` | Hasanşeyh Belediyesi | Tokat | Belde | 0 |  |  |
| 576 | `hatipli-belediyesi` | Hatipli Belediyesi | Tokat | Belde | 0 |  |  |
| 577 | `kuscu-belediyesi` | Kuşçu Belediyesi | Tokat | Belde | 0 |  |  |
| 578 | `tokat-kinik-belediyesi` | Kınık Belediyesi | Tokat | Belde | 0 |  |  |
| 579 | `serenli-belediyesi` | Serenli Belediyesi | Tokat | Belde | 0 |  |  |
| 580 | `tanoba-belediyesi` | Tanoba Belediyesi | Tokat | Belde | 0 |  |  |
| 581 | `yolkonak-belediyesi` | Yolkonak Belediyesi | Tokat | Belde | 0 |  |  |
| 582 | `yolustu-belediyesi` | Yolüstü Belediyesi | Tokat | Belde | 0 |  |  |
| 583 | `camlibel-belediyesi` | Çamlıbel Belediyesi | Tokat | Belde | 0 |  |  |
| 584 | `tokat-cat-belediyesi` | Çat Belediyesi | Tokat | Belde | 0 |  |  |
| 585 | `cevrecik-belediyesi` | Çevrecik Belediyesi | Tokat | Belde | 0 |  |  |
| 586 | `uzumoren-belediyesi` | Üzümören Belediyesi | Tokat | Belde | 0 |  |  |
| 587 | `akpazar-belediyesi` | Akpazar Belediyesi | Tunceli | Belde | 0 |  |  |
| 588 | `kizilcasogut-belediyesi` | Kızılcasöğüt Belediyesi | Uşak | Belde | 0 |  |  |
| 589 | `usak-pinarbasi-belediyesi` | Pınarbaşı Belediyesi | Uşak | Belde | 0 |  |  |
| 590 | `selcikler-belediyesi` | Selçikler Belediyesi | Uşak | Belde | 0 |  |  |
| 591 | `tatar-belediyesi` | Tatar Belediyesi | Uşak | Belde | 0 |  |  |
| 592 | `yelegen-belediyesi` | Yeleğen Belediyesi | Uşak | Belde | 0 |  |  |
| 593 | `tesvikiye-belediyesi` | Teşvikiye Belediyesi | Yalova | Belde | 0 |  |  |
| 594 | `arapli-belediyesi` | Araplı Belediyesi | Yozgat | Belde | 0 |  |  |
| 595 | `bahadin-belediyesi` | Bahadın Belediyesi | Yozgat | Belde | 0 |  |  |
| 596 | `baydigin-belediyesi` | Baydiğin Belediyesi | Yozgat | Belde | 0 |  |  |
| 597 | `belekcahan-belediyesi` | Belekçahan Belediyesi | Yozgat | Belde | 0 |  |  |
| 598 | `dedefakili-belediyesi` | Dedefakılı Belediyesi | Yozgat | Belde | 0 |  |  |
| 599 | `eymir-belediyesi` | Eymir Belediyesi | Yozgat | Belde | 0 |  |  |
| 600 | `gulsehri-belediyesi` | Gülşehri Belediyesi | Yozgat | Belde | 0 |  |  |
| 601 | `halikoy-belediyesi` | Halıköy Belediyesi | Yozgat | Belde | 0 |  |  |
| 602 | `karayakup-belediyesi` | Karayakup Belediyesi | Yozgat | Belde | 0 |  |  |
| 603 | `konuklar-belediyesi` | Konuklar Belediyesi | Yozgat | Belde | 0 |  |  |
| 604 | `olukozu-belediyesi` | Oluközü Belediyesi | Yozgat | Belde | 0 |  |  |
| 605 | `ovakent-belediyesi` | Ovakent Belediyesi | Yozgat | Belde | 0 |  |  |
| 606 | `ozan-belediyesi` | Ozan Belediyesi | Yozgat | Belde | 0 |  |  |
| 607 | `uzunlu-belediyesi` | Uzunlu Belediyesi | Yozgat | Belde | 0 |  |  |
| 608 | `yamacli-belediyesi` | Yamaçlı Belediyesi | Yozgat | Belde | 0 |  |  |
| 609 | `yozgat-yenipazar-belediyesi` | Yenipazar Belediyesi | Yozgat | Belde | 0 |  |  |
| 610 | `yeniyer-belediyesi` | Yeniyer Belediyesi | Yozgat | Belde | 0 |  |  |
| 611 | `cigdemli-belediyesi` | Çiğdemli Belediyesi | Yozgat | Belde | 0 |  |  |
| 612 | `ozukavak-belediyesi` | Özükavak Belediyesi | Yozgat | Belde | 0 |  |  |
| 613 | `beycuma-belediyesi` | Beycuma Belediyesi | Zonguldak | Belde | 0 |  |  |
| 614 | `filyos-belediyesi` | Filyos Belediyesi | Zonguldak | Belde | 0 |  |  |
| 615 | `gelik-belediyesi` | Gelik Belediyesi | Zonguldak | Belde | 0 |  |  |
| 616 | `gumeli-belediyesi` | Gümeli Belediyesi | Zonguldak | Belde | 0 |  |  |
| 617 | `zonguldak-karaman-belediyesi` | Karaman Belediyesi | Zonguldak | Belde | 0 |  |  |
| 618 | `muslu-belediyesi` | Muslu Belediyesi | Zonguldak | Belde | 0 |  |  |
| 619 | `ormanli-belediyesi` | Ormanlı Belediyesi | Zonguldak | Belde | 0 |  |  |
| 620 | `kalkim-belediyesi` | Kalkım Belediyesi | Çanakkale | Belde | 0 |  |  |
| 621 | `kavakkoy-belediyesi` | Kavakköy Belediyesi | Çanakkale | Belde | 0 |  |  |
| 622 | `cankiri-dodurga-belediyesi` | Dodurga Belediyesi | Çankırı | Belde | 0 |  |  |
| 623 | `sacak-belediyesi` | Saçak Belediyesi | Çankırı | Belde | 0 |  |  |
| 624 | `cardakli-belediyesi` | Çardaklı Belediyesi | Çankırı | Belde | 0 |  |  |
| 625 | `astavul-belediyesi` | Aştavul Belediyesi | Çorum | Belde | 0 |  |  |
| 626 | `duvenci-belediyesi` | Düvenci Belediyesi | Çorum | Belde | 0 |  |  |
| 627 | `balveren-belediyesi` | Balveren Belediyesi | Şırnak | Belde | 0 |  |  |
| 628 | `basverimli-belediyesi` | Başverimli Belediyesi | Şırnak | Belde | 0 |  |  |
| 629 | `findik-belediyesi` | Fındık Belediyesi | Şırnak | Belde | 0 |  |  |
| 630 | `gorumlu-belediyesi` | Görümlü Belediyesi | Şırnak | Belde | 0 |  |  |
| 631 | `hilal-belediyesi` | Hilal Belediyesi | Şırnak | Belde | 0 |  |  |
| 632 | `sirtkoy-belediyesi` | Sırtköy Belediyesi | Şırnak | Belde | 0 |  |  |
| 633 | `uzungecit-belediyesi` | Uzungeçit Belediyesi | Şırnak | Belde | 0 |  |  |
| 634 | `caliskan-belediyesi` | Çalışkan Belediyesi | Şırnak | Belde | 0 |  |  |
| 635 | `senoba-belediyesi` | Şenoba Belediyesi | Şırnak | Belde | 0 |  |  |

## 2. Aday bulundu ama reddedildi (181)

Tarayıcı bir adres buldu ama belediyeye ait/portal gibi görünmediği için kullanmadı. Adayı kontrol edin; doğruysa elle girin.

| # | Kısa ad (JSON anahtarı) | Belediye | İl | Tür | e-Devlet hizmet | Bulunan aday / neden |
|--:|---|---|---|---|--:|---|
| 1 | `yozgat-aydincik-belediyesi` | Yozgat Aydıncık Belediyesi | Yozgat | İlçe | 18 | https://www.belediye.gov.tr/ |
| 2 | `uzundere-belediyesi` | Uzundere Belediyesi | Erzurum | İlçe | 17 | https://canli.belediye.gov.tr/vpos/debt-inquiry/natural-type-person-form?token=e4a303b1-4fce-4bad-9bfc-be4c86f6e552<br>https://www.uzundere.bel.tr/duyuru/aralik-ayi-uzundere-belediyesi-meclis-toplantisi-81 |
| 3 | `gemerek-belediyesi` | Gemerek Belediyesi | Sivas | İlçe | 17 | https://gemerek.bel.tr/duyurular/vatandaslarimiza-online-odeme-kolayligi |
| 4 | `golyaka-belediyesi` | Gölyaka Belediyesi | Düzce | İlçe | 16 | https://www.golyaka.bel.tr/detay/170/itfaiye-hizmetleri<br>https://www.golyaka.bel.tr/detay/175/detay/170/itfaiye-hizmetleri |
| 5 | `cicekpinar-belediyesi` | Çiçekpınar Belediyesi | Isparta | Belde | 16 | https://cicekpinar.bel.tr/tr/duyurular/21-haziran-2026-pazar-gunu-saat-1100de-belediye-onu-6002 |
| 6 | `yigilca-belediyesi` | Yığılca Belediyesi | Düzce | İlçe | 15 | https://www.yigilca.bel.tr/detay/20/itfaiye-hizmetleri<br>https://www.yigilca.bel.tr/detay/26/online-odeme |
| 7 | `cilimli-belediyesi` | Çilimli Belediyesi | Düzce | İlçe | 15 | https://www.cilimli.bel.tr/detay/77/itfaiye-hizmetleri<br>https://www.cilimli.bel.tr/detay/81/e-belediye-sistemi |
| 8 | `osmancik-belediyesi` | Osmancık Belediyesi | Çorum | İlçe | 15 | https://www.belediye.gov.tr/ |
| 9 | `isparta-belediyesi` | Isparta Belediyesi | Isparta | İl | 14 | https://www.isparta.bel.tr/cenaze-islemleri<br>https://www.isparta.bel.tr/su-abone-islemleri |
| 10 | `nigde-belediyesi` | Niğde Belediyesi | Niğde | İl | 14 | http://nigde.bel.tr/kurumlar/nigde.bel.tr/YAYIN/docx-pdf/su-kanal/Nigde-Belediyesi-2025_2029-Stratejik-Plan-SON.pdf |
| 11 | `kandira-belediyesi` | Kandıra Belediyesi | Kocaeli | İlçe | 14 | https://www.kandira.bel.tr/duyuru/proje/cenaze-hizmetleri-binamiz-hizmete-girdi<br>https://www.kandira.bel.tr/duyuru/tabela-proje-calismasi-turkiye-belediyeler-birligi |
| 12 | `unye-belediyesi` | Ünye Belediyesi | Ordu | İlçe | 14 | https://www.unye.bel.tr/haberler/guncel-haberler/unye-belediyesinden-karla-mucadelede-kesintisiz-mesai/<br>https://www.unye.bel.tr/haberler/guncel-haberler/unye-belediyesinden-metruk-yapilara-karsi-kararli-mucadele/ |
| 13 | `geyve-belediyesi` | Geyve Belediyesi | Sakarya | İlçe | 14 | https://www.geyve.bel.tr/geyve-belediyesi-aralik-ayi-meclis-toplantisi-gerceklestirildi<br>https://www.geyve.bel.tr/ilce-belediyeleri-iletisim-bilgileri |
| 14 | `karasu-belediyesi` | Karasu Belediyesi | Sakarya | İlçe | 14 | https://www.karasu.bel.tr/ilce-belediyeleri |
| 15 | `sivas-altinyayla-belediyesi` | Sivas Altınyayla Belediyesi | Sivas | İlçe | 14 | https://www.altinyayla.bel.tr/?&Syf=1&Id=399792&pt=Duyurular |
| 16 | `cerkezkoy-belediyesi` | Çerkezköy Belediyesi | Tekirdağ | İlçe | 14 | https://cerkezkoy.bel.tr/duyuru-detay/hurdaatil-araclarin-toplatilmasi |
| 17 | `karadeniz-eregli-belediyesi` | Karadeniz Ereğli Belediyesi | Zonguldak | İlçe | 14 | https://www.kdzeregli.bel.tr/detay/65-cenaze-hizmetleri |
| 18 | `tekke-belediyesi` | Tekke Belediyesi | Gümüşhane | Belde | 14 | https://www.tekke.bel.tr/manset/arac-ve-makine-parkimizi-guclendirmeye-devam-ediyoruz/ |
| 19 | `ellek-belediyesi` | Ellek Belediyesi | Osmaniye | Belde | 14 | https://www.ellek.bel.tr/haber/tema/belediye/uploads/haberler/online-belediye-sistemi-hizmetinize-sunulmustur.jpg |
| 20 | `aksaray-belediyesi` | Aksaray Belediyesi | Aksaray | İl | 13 | https://www.aksaray.bel.tr/Borc |
| 21 | `kestel-belediyesi` | Kestel Belediyesi | Bursa | İlçe | 13 | https://canli.belediye.gov.tr/vpos/debt-inquiry/natural-type-person-form?token=18cfc01d-3cda-4e46-8ac5-7d67253238d0 |
| 22 | `delice-belediyesi` | Delice Belediyesi | Kırıkkale | İlçe | 13 | https://www.delice.bel.tr/delice-belediyesi.html<br>https://www.delice.bel.tr/delice-belediyesi/kurumsal/1/ |
| 23 | `soma-belediyesi` | Soma Belediyesi | Manisa | İlçe | 13 | https://canli.belediye.gov.tr/vpos/debt-inquiry/natural-type-person-form?token=2b37abfc-5d5b-46e2-9d17-5916488d41cf |
| 24 | `canik-belediyesi` | Canik Belediyesi | Samsun | İlçe | 13 | https://www.canik.bel.tr/e-belediye-hizmetleri<br>https://www.canik.bel.tr/e-belediye-rayic-sorgulama |
| 25 | `bala-belediyesi` | Bala Belediyesi | Ankara | İlçe | 12 | https://www.bala.bel.tr/taziye-hizmetleri<br>https://www.belediye.gov.tr/ |
| 26 | `eskipazar-belediyesi` | Eskipazar Belediyesi | Karabük | İlçe | 12 | https://www.belediye.gov.tr/ |
| 27 | `ikizce-belediyesi` | İkizce Belediyesi | Ordu | İlçe | 12 | http://www.ikizce.bel.tr/ikizce-belediyespor-33763.aspx<br>http://www.ikizce.bel.tr/ikizcet-c-ikizce-belediye-baskanligi-banka-promosyonu-ihale-karari-ve-ilani-34333.aspx |
| 28 | `finike-belediyesi` | Finike Belediyesi | Antalya | İlçe | 11 | https://canli.belediye.gov.tr/vpos/debt-inquiry/natural-type-person-form?token=a8d9649b-05d3-43a0-99c0-afa34067df60<br>https://www.finike.bel.tr/FinikeBelediyeTv |
| 29 | `yildizeli-belediyesi` | Yıldızeli Belediyesi | Sivas | İlçe | 11 | https://yildizeli.bel.tr/hizmetler<br>https://yildizeli.bel.tr/hizmetler/e-belediye-odeme |
| 30 | `zonguldak-karapinar-belediyesi` | Zonguldak Karapınar Belediyesi | Zonguldak | Belde | 11 | https://giris.belediye.gov.tr/Login.aspx |
| 31 | `erzurum-buyuksehir-belediyesi` | Erzurum Büyükşehir Belediyesi | Erzurum | Büyükşehir | 10 | https://www.erzurum.bel.tr/cenaze-hizmetleri<br>https://www.erzurum.bel.tr/evlendirme-hizmetleri |
| 32 | `mardin-buyuksehir-belediyesi` | Mardin Büyükşehir Belediyesi | Mardin | Büyükşehir | 10 | https://www.belediye.gov.tr/ |
| 33 | `hakkari-belediyesi` | Hakkari Belediyesi | Hakkari | İl | 10 | https://www.belediye.gov.tr/<br>https://www.hakkari.bel.tr/cenaze-islemleri |
| 34 | `karabuk-belediyesi` | Karabük Belediyesi | Karabük | İl | 10 | https://karabuk.bel.tr/komisyonlar.asp?m=2&katid=34<br>https://www.karabuk.bel.tr/icerik.asp?i_id=54 |
| 35 | `akcaabat-belediyesi` | Akçaabat Belediyesi | Trabzon | İlçe | 10 | https://canli.belediye.gov.tr/login<br>https://giris.belediye.gov.tr/Login.aspx?IsApplicationRequest=true |
| 36 | `yahyali-belediyesi` | Yahyalı Belediyesi | Kayseri | İlçe | 9 | https://www.yahyali.bel.tr/bilgi/online-odeme |
| 37 | `kizilkaya-belediyesi` | Kızılkaya Belediyesi | Burdur | Belde | 9 | https://canli.belediye.gov.tr/vpos/debt-inquiry/natural-type-person-form?token=a71005fb-1506-4a14-a57c-0ca75f647de6<br>https://www.kizilkaya.bel.tr/evlendirme-hizmetleri/ |
| 38 | `mersin-buyuksehir-belediyesi` | Mersin Büyükşehir Belediyesi | Mersin | Büyükşehir | 8 | https://www.mersin.bel.tr/kurumsal/belediye-hizmetici-egitim-kurulu<br>https://www.mersin.bel.tr/kurumsal/ilce-belediyeler |
| 39 | `cumayeri-belediyesi` | Cumayeri Belediyesi | Düzce | İlçe | 8 | https://www.cumayeri.bel.tr/detay/20/e-belediye-sistemi<br>https://www.cumayeri.bel.tr/detay/30/itfaiye-hizmetleri |
| 40 | `sarioglan-belediyesi` | Sarıoğlan Belediyesi | Kayseri | İlçe | 8 | https://www.belediye.gov.tr/<br>https://www.sarioglan.bel.tr/evlendirme-hizmetleri |
| 41 | `arsin-belediyesi` | Arsin Belediyesi | Trabzon | İlçe | 8 | https://arsin.bel.tr/fck-sayfalar.aspx?id=3044<br>https://giris.belediye.gov.tr/Login.aspx?IsApplicationRequest=true |
| 42 | `ezine-belediyesi` | Ezine Belediyesi | Çanakkale | İlçe | 8 | https://www.ezine.bel.tr/ezine-belediye-baskani |
| 43 | `silifke-belediyesi` | Silifke Belediyesi | Mersin | İlçe | 6 | http://www.silifke.bel.tr/haber/silifke-belediyesi-aralik-ayi-meclis-toplantisi-gerceklestirildi-2026-12-10-1 |
| 44 | `sapanca-belediyesi` | Sapanca Belediyesi | Sakarya | İlçe | 6 | https://www.sapanca.bel.tr/hizmet/toplum-ve-aile-hizmetleri<br>https://www.sapanca.bel.tr/sayfa/toplum-ve-aile-hizmetleri |
| 45 | `suleymanpasa-belediyesi` | Süleymanpaşa Belediyesi | Tekirdağ | İlçe | 6 | https://suleymanpasa.bel.tr/tahsilat |
| 46 | `ciftlikkoy-belediyesi` | Çiftlikköy Belediyesi | Yalova | İlçe | 6 | https://www.yalovaciftlikkoy.bel.tr/sayfa/itfaiye |
| 47 | `samsun-buyuksehir-belediyesi` | Samsun Büyükşehir Belediyesi | Samsun | Büyükşehir | 5 | https://ebysweb.belediye.gov.tr/ |
| 48 | `yavuzeli-belediyesi` | Yavuzeli Belediyesi | Gaziantep | İlçe | 5 | https://www.belediye.gov.tr/ |
| 49 | `cankiri-belediyesi` | Çankırı Belediyesi | Çankırı | İl | 4 | https://cankiri.bel.tr/duyurular/belediye-hizmetlerinde-gonullu-katilim-yonetmeligi<br>https://cankiri.bel.tr/sayfa/e-belediye-hizmetleri |
| 50 | `toroslar-belediyesi` | Toroslar Belediyesi | Mersin | İlçe | 4 | https://toroslar-bld.gov.tr/sayfa/evlenme-islemleri |
| 51 | `bingol-belediyesi` | Bingöl Belediyesi | Bingöl | İl | 3 | https://www.bingol.bel.tr/tr/cenaze-islemleri-2 |
| 52 | `sinop-belediyesi` | Sinop Belediyesi | Sinop | İl | 3 | https://www.sinop.bel.tr/cenaze-hizmetleri<br>https://www.sinop.bel.tr/park-bahce-hizmetleri |
| 53 | `yakakent-belediyesi` | Yakakent Belediyesi | Samsun | İlçe | 3 | https://yakakent.bel.tr/haber/010b94dd57f0bf97 |
| 54 | `ercis-belediyesi` | Erciş Belediyesi | Van | İlçe | 2 | https://www.ercis.bel.tr/mahalleler |
| 55 | `bozova-belediyesi` | Bozova Belediyesi | Şanlıurfa | İlçe | 2 | https://www.bozova.bel.tr/foto/kadin-ve-aile-hizmetleri-calismalari |
| 56 | `isparta-gonen-belediyesi` | Isparta Gönen Belediyesi | Isparta | İlçe | 1 | https://gonen.bel.tr/evlendirmeislemleri |
| 57 | `sariveliler-belediyesi` | Sarıveliler Belediyesi | Karaman | İlçe | 1 | https://www.sariveliler.bel.tr/hizmetler/cenaze-islemleri/10/ |
| 58 | `bogazliyan-belediyesi` | Boğazlıyan Belediyesi | Yozgat | İlçe | 1 | https://bogazliyan.bel.tr/haberler/online-odeme-ve-e-belediye-hizmetleri-hayirli-olsun<br>https://bogazliyan.bel.tr/proje/baskan-cosar-bogazliyan-icin-yeni-yatirim-ve-hizmet-mujdesi-verdi/8 |
| 59 | `goktepe-belediyesi` | Göktepe Belediyesi | Karaman | Belde | 1 | https://goktepe.bel.tr/hizmetler/cenaze-islemleri/14/ |
| 60 | `guneyyurt-belediyesi` | Güneyyurt Belediyesi | Karaman | Belde | 1 | https://www.guneyyurt.bel.tr/hizmetler/muhtarlik-ve-mahalle-hizmetleri/14/<br>https://www.guneyyurt.bel.tr/kurumsal/e-belediye-hizmetleri/15/ |
| 61 | `konakli-belediyesi` | Konaklı Belediyesi | Niğde | Belde | 1 | https://www.nigdekonakli.bel.tr/hizmetler/cenaze-islemleri/19/ |
| 62 | `sincik-belediyesi` | Sincik Belediyesi | Adıyaman | İlçe | 0 | https://www.sincik.bel.tr/haber/yeni-belediye-hizmet-binasi-insaati-tamamlandi |
| 63 | `basmakci-belediyesi` | Başmakçı Belediyesi | Afyonkarahisar | İlçe | 0 | https://www.basmakci.bel.tr/haber/tema/belediye/uploads/haberler/turkiye-belediyeler-birligi-tarafindan-ilcemize-hibe-edilen-ekskavator-teslim-toreni_1.jpg<br>https://www.basmakci.bel.tr/haber/turkiye-belediyeler-birligi-tarafindan-ilcemize-hibe-edilen-ekskavator-teslim-toreni.html |
| 64 | `hamamozu-belediyesi` | Hamamözü Belediyesi | Amasya | İlçe | 0 | https://hamamozu.bel.tr/haber/belediye-baskanimiz-cihan-demir-ve-belediye-meclis-uyemiz-mahmut-cam-ankara-da-duzenlenen-enerji-kentleri-birligi-olagan-meclis-toplantisi-na-katilim-sagladi.html<br>https://hamamozu.bel.tr/haber/ilcemiz-kaymakami-ertugrul-arslan-ve-belediye-baskanimiz-cihan-demir-2025-2026-egitim-ogretim-yili-karne-dagitim-toreni-ne-katilarak-ogrencilerimizin-karne-heyecanina-ortak-oldular.html |
| 65 | `demre-belediyesi` | Demre Belediyesi | Antalya | İlçe | 0 | https://www.demre.bel.tr/icerikler/147-demre-belediyesi-dolmus-saatleri.html |
| 66 | `patnos-belediyesi` | Patnos Belediyesi | Ağrı | İlçe | 0 | https://www.patnos.bel.tr/aidat-sorgulama |
| 67 | `solhan-belediyesi` | Solhan Belediyesi | Bingöl | İlçe | 0 | https://solhan.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://solhan.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online |
| 68 | `yayladere-belediyesi` | Yayladere Belediyesi | Bingöl | İlçe | 0 | https://www.yayladere.bel.tr/foto/yayladere-de-hizmet-var<br>https://www.yayladere.bel.tr/haber/hizmetin-yeni-adresi-yayladere-belediyesi |
| 69 | `guroymak-belediyesi` | Güroymak Belediyesi | Bitlis | İlçe | 0 | https://www.guroymak.bel.tr/proje/guroymak-yeni-belediye-hizmet-binasi_18794/<br>https://www.guroymak.bel.tr/sayfa/itfaiye-hizmetleri-mudurlugu_294/ |
| 70 | `beyagac-belediyesi` | Beyağaç Belediyesi | Denizli | İlçe | 0 | https://www.beyagac.bel.tr/hizmet/temizlik-ve-cevre-hizmetleri |
| 71 | `hani-belediyesi` | Hani Belediyesi | Diyarbakır | İlçe | 0 | https://www.hani.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://www.hani.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online-arsa-arazi-rayic-bedellerinizi-sorgulayabilir-ve |
| 72 | `kayapinar-belediyesi` | Kayapınar Belediyesi | Diyarbakır | İlçe | 0 | https://www.belediye.gov.tr/<br>https://www.kayapinar.bel.tr/birim/kadin-ve-aile-hizmetleri-müdürlüğü.html |
| 73 | `kocakoy-belediyesi` | Kocaköy Belediyesi | Diyarbakır | İlçe | 0 | https://www.belediye.gov.tr/ |
| 74 | `kulp-belediyesi` | Kulp Belediyesi | Diyarbakır | İlçe | 0 | https://www.kulp.bel.tr/birim/kadin-ve-aile-hizmetleri-mudurlugu<br>https://www.kulp.bel.tr/haber/kulp-ilcesinin-ilk-otogari-torenle-hizmete-sunuldu |
| 75 | `cinar-belediyesi` | Çınar Belediyesi | Diyarbakır | İlçe | 0 | https://cinar.bel.tr/ |
| 76 | `maden-belediyesi` | Maden Belediyesi | Elazığ | İlçe | 0 | https://www.maden.bel.tr/duyurular/e-belediyecilik-sistemine-gecis |
| 77 | `otlukbeli-belediyesi` | Otlukbeli Belediyesi | Erzincan | İlçe | 0 | https://otlukbeli.bel.tr/haberler/belediye-hizmet-binamiz-tamamlandi |
| 78 | `refahiye-belediyesi` | Refahiye Belediyesi | Erzincan | İlçe | 0 | https://refahiye.bel.tr/haberler/belediye-baskanimiz-sayin-fatih-kok-ramazan-bayrami-vesilesiyle-belediyemiz-hizmet-binasinda-belediye-personelleriyle-bayramlasti<br>https://refahiye.bel.tr/haberler/tesekkurler-refahiyem-19-bal-festivalimize-katilan-tum-vatandaslarimiza-tesekkur-ederim-fatih-kok-refahiye-belediye-baskani |
| 79 | `uzumlu-belediyesi` | Üzümlü Belediyesi | Erzincan | İlçe | 0 | https://uzumlu.bel.tr/2025/06/17/uzumlu-belediyesi-ziraat-bankasindan-online-odeme-hizmeti-acildi/ |
| 80 | `senkaya-belediyesi` | Şenkaya Belediyesi | Erzurum | İlçe | 0 | https://senkaya.bel.tr//haber/%C5%9Fenkaya-belediyesi-ve-hizmet-i%C5%9F-sendikas%C4%B1-enflasyonun-%C3%BCzerinde-anla%C5%9Fmaya-vard%C4%B1 |
| 81 | `beylikova-belediyesi` | Beylikova Belediyesi | Eskişehir | İlçe | 0 | https://www.beylikova.bel.tr/gerekli-bilgiler/cenaze-islemleri |
| 82 | `dogankent-belediyesi` | Doğankent Belediyesi | Giresun | İlçe | 0 | https://dogankent.bel.tr/Sayfa/60/evlendirme<br>https://dogankent.bel.tr/Sayfa/60/evlendirme-islemleri |
| 83 | `canakci-belediyesi` | Çanakçı Belediyesi | Giresun | İlçe | 0 | https://www.canakci.bel.tr/ilce-merkezi-parke-tasi-doseme-islemi-bitti.html |
| 84 | `kurtun-belediyesi` | Kürtün Belediyesi | Gümüşhane | İlçe | 0 | https://kurtun.bel.tr/haberler/dijitale-belediyecilikte-hiz-kesmiyoruz |
| 85 | `basyayla-belediyesi` | Başyayla Belediyesi | Karaman | İlçe | 0 | https://www.basyayla.bel.tr/tr/haber/basyayla-belediyesi-e-belediye-e-odeme-sistemi-44 |
| 86 | `kagizman-belediyesi` | Kağızman Belediyesi | Kars | İlçe | 0 | http://www.kagizman.bel.tr/cenaze-hizmetleri<br>http://www.kagizman.bel.tr/online-islemler-kullanim-hakkinda |
| 87 | `akkisla-belediyesi` | Akkışla Belediyesi | Kayseri | İlçe | 0 | https://giris.belediye.gov.tr/Login.aspx?IsApplicationRequest=true |
| 88 | `altinekin-belediyesi` | Altınekin Belediyesi | Konya | İlçe | 0 | https://85.105.205.63/<br>https://www.altinekin.bel.tr/haber/haber/turkiye-belediyeler-birligi-ziyaretimiz |
| 89 | `celtik-belediyesi` | Çeltik Belediyesi | Konya | İlçe | 0 | https://www.celtik.bel.tr/guncel/haber/66/belediye-hizmet-binamizin-dualarla-acilisini-gerceklestirdik<br>https://www.celtik.bel.tr/hizmetler/e-belediye-hizmetleri |
| 90 | `pehlivankoy-belediyesi` | Pehlivanköy Belediyesi | Kırklareli | İlçe | 0 | https://www.pehlivankoy.bel.tr/ilcemizin-kalbi-cumhuriyet-meydanimiz-yeni-yuzuyle-hizmetinizde/29/ |
| 91 | `arguvan-belediyesi` | Arguvan Belediyesi | Malatya | İlçe | 0 | https://www.arguvan.bel.tr/d/85/evlenme-dosyalarinda-bulunacak-belgeler |
| 92 | `malatya-kale-belediyesi` | Kale Belediyesi | Malatya | İlçe | 0 | https://www.malatyakale.bel.tr/haber/aritma-tesisleri-daire-baskani-faik-dincer-erkan-aritma-sube-muduru-aziz-mahmut-ozcan-aritma-planlama-ve-yatirim-sefi-mustafa-firinci-ve-ilce-hizmetleri-sube-muduru-okan-orhan-i-belediyemizde-agirladik<br>https://www.malatyakale.bel.tr/haber/kale-belediye-baskanimiz-sayin-ihsan-ozbay-ve-elazig-karayollari-8-bolge-muduru-sayin-yusuf-gunes-in-is-birligi-icerisinde-ilcemize-kazandirmasi-planlanan-yol-kenari-kaldirim-projesi-ve-calismasi-baslatilmistir-kale-ilcemize-hayirli-olsun |
| 93 | `yesilli-belediyesi` | Yeşilli Belediyesi | Mardin | İlçe | 0 | https://www.belediye.gov.tr/ |
| 94 | `haskoy-belediyesi` | Hasköy Belediyesi | Muş | İlçe | 0 | https://giris.belediye.gov.tr/Login.aspx |
| 95 | `korkut-belediyesi` | Korkut Belediyesi | Muş | İlçe | 0 | https://giris.belediye.gov.tr/Login.aspx |
| 96 | `malazgirt-belediyesi` | Malazgirt Belediyesi | Muş | İlçe | 0 | http://212.156.91.74:443/<br>https://www.malazgirt.bel.tr/duyuru/online-odeme-sayfamiz-acilmistir.html |
| 97 | `camardi-belediyesi` | Çamardı Belediyesi | Niğde | İlçe | 0 | https://www.camardi.bel.tr/haber/belediyemiz-e-belediye-sistemi-ile-hizmetinizde |
| 98 | `gurgentepe-belediyesi` | Gürgentepe Belediyesi | Ordu | İlçe | 0 | https://www.gurgentepe.bel.tr/haber/gurgentepe-belediyesi-arsa-satis-ilani<br>https://www.gurgentepe.bel.tr/haber/haber/gurgentepe-belediyesi-arsa-satis-ilani |
| 99 | `camas-belediyesi` | Çamaş Belediyesi | Ordu | İlçe | 0 | https://www.camas.bel.tr/Detay/dogal-guzellikleriyle-ziyaretcilerini-buyuleyen-camas-kanyon-tesislerini-torenle-hizmete-actik.html |
| 100 | `kaynarca-belediyesi` | Kaynarca Belediyesi | Sakarya | İlçe | 0 | https://www.sakaryakaynarca.bel.tr/etkinlikler |
| 101 | `kavak-belediyesi` | Kavak Belediyesi | Samsun | İlçe | 0 | https://www.samsunkavak.bel.tr/haber/ilcemizde-hizmet-vermeye-baslayan-acemzade-kadayif |
| 102 | `baykan-belediyesi` | Baykan Belediyesi | Siirt | İlçe | 0 | https://www.belediye.gov.tr/ |
| 103 | `eruh-belediyesi` | Eruh Belediyesi | Siirt | İlçe | 0 | https://www.eruh.bel.tr/haber/baskanimiz-cevher-ciftci-memleketimize-hizmet-yolunda-ankara-da-cesitli-temaslarda-bulundu.html |
| 104 | `kurtalan-belediyesi` | Kurtalan Belediyesi | Siirt | İlçe | 0 | https://www.belediye.gov.tr/ |
| 105 | `ayancik-belediyesi` | Ayancık Belediyesi | Sinop | İlçe | 0 | https://www.ayancik.bel.tr/detay/haber/780/ilce-kaymakamimiz-ahmed-celik-ve-belediye-baskanimiz-hayrettin-kaya-12-mart-istiklal-marsi-nin-kabulu-nun-105-yili-ve-mehmet-akif-ersoy-u-anma-gunu-munasebetiyle-duzenlenen-programa-katildi/<br>https://www.ayancik.bel.tr/detay/sayfa/itfaiye-hizmetleri/ |
| 106 | `dikmen-belediyesi` | Dikmen Belediyesi | Sinop | İlçe | 0 | https://www.dikmen.bel.tr/sayfa/cenaze-islemleri/ |
| 107 | `duragan-belediyesi` | Durağan Belediyesi | Sinop | İlçe | 0 | https://www.duragan.bel.tr/taziye-hizmetleri |
| 108 | `erfelek-belediyesi` | Erfelek Belediyesi | Sinop | İlçe | 0 | https://www.erfelek.bel.tr/sayfa/cenaze-islemleri/ |
| 109 | `gerze-belediyesi` | Gerze Belediyesi | Sinop | İlçe | 0 | https://www.gerze.bel.tr/sayfa/cenaze-islemleri/<br>https://www.gerze.bel.tr/sayfa/gerze-belediyesi/ |
| 110 | `sarayduzu-belediyesi` | Saraydüzü Belediyesi | Sinop | İlçe | 0 | https://www.sarayduzu.bel.tr/haber/ilcemize-ve-belediyemize-hayirli-olsun |
| 111 | `golova-belediyesi` | Gölova Belediyesi | Sivas | İlçe | 0 | https://www.belediye.gov.tr/ |
| 112 | `zara-belediyesi` | Zara Belediyesi | Sivas | İlçe | 0 | http://gateway.zara.bel.tr:9696<br>https://www.zara.bel.tr/./redirect.php?url=http://gateway.zara.bel.tr:9696 |
| 113 | `malkara-belediyesi` | Malkara Belediyesi | Tekirdağ | İlçe | 0 | https://www.malkara.bel.tr/hizmetler/park-ve-bahce-hizmetleri |
| 114 | `sulusaray-belediyesi` | Sulusaray Belediyesi | Tokat | İlçe | 0 | https://www.belediye.gov.tr/ |
| 115 | `hayrat-belediyesi` | Hayrat Belediyesi | Trabzon | İlçe | 0 | https://www.hayrat.bel.tr/Sayfa/16/evlendirme<br>https://www.hayrat.bel.tr/Sayfa/16/evlendirme-islemleri |
| 116 | `pulumur-belediyesi` | Pülümür Belediyesi | Tunceli | İlçe | 0 | https://www.pulumur.bel.tr/haber/haber/turkiye-belediyeler-birligi-baskan-vekilligi-secimini-kazanan<br>https://www.pulumur.bel.tr/haber/turkiye-belediyeler-birligi-baskan-vekilligi-secimini-kazanan |
| 117 | `esme-belediyesi` | Eşme Belediyesi | Uşak | İlçe | 0 | https://esme.bel.tr/gundem/duyurular/esme-belediyesi-et-satis-noktasi-hizmete-aciliyor<br>https://esme.bel.tr/kurumsal/basvuru-rehberi/su-abone-islemleri |
| 118 | `gevas-belediyesi` | Gevaş Belediyesi | Van | İlçe | 0 | https://www.gevas.bel.tr/hizmetler/cenaze-islemleri/15/ |
| 119 | `muradiye-belediyesi` | Muradiye Belediyesi | Van | İlçe | 0 | https://www.muradiye.bel.tr/haber/30/esbaskanlarimiz-turkiye-belediyeler-birligitbb-meclis-toplantisina-katilim-sagladilar<br>https://www.muradiye.bel.tr/haber/67/muradiye-belediyesi-ogrencilere-kirtasiye-yardiminda-bulunuyor |
| 120 | `van-saray-belediyesi` | Saray Belediyesi | Van | İlçe | 0 | https://www.belediye.gov.tr/ |
| 121 | `ozalp-belediyesi` | Özalp Belediyesi | Van | İlçe | 0 | https://www.belediye.gov.tr/ |
| 122 | `saraykent-belediyesi` | Saraykent Belediyesi | Yozgat | İlçe | 0 | https://www.saraykent.bel.tr/ilan/ilan-yozgat-ili-saraykent-belediye-baskanligi-sosyal-yardim-ve-hizmet-esaslari-yonetmeligi.html |
| 123 | `eceabat-belediyesi` | Eceabat Belediyesi | Çanakkale | İlçe | 0 | https://www.eceabat.bel.tr/cenaze-islemleri<br>https://www.eceabat.bel.tr/evlendirme-islemleri |
| 124 | `korgun-belediyesi` | Korgun Belediyesi | Çankırı | İlçe | 0 | https://www.korgun.bel.tr/haber/belediye-hizmet-binamizin-yeni-tabelasi-ilcemize-hayirli-olsun |
| 125 | `lacin-belediyesi` | Laçin Belediyesi | Çorum | İlçe | 0 | https://www.lacin.bel.tr/genel-idare-hizmetleri-18.html |
| 126 | `ceylanpinar-belediyesi` | Ceylanpınar Belediyesi | Şanlıurfa | İlçe | 0 | https://www.belediye.gov.tr/e-belediye-giris<br>https://www.ceylanpinar.bel.tr/haber/kırsal-mahallelerimize-hizmet-götürmeye-devam-ediyoruz |
| 127 | `halfeti-belediyesi` | Halfeti Belediyesi | Şanlıurfa | İlçe | 0 | https://www.halfeti.bel.tr/tr/detay/cenaze-islemleri/6 |
| 128 | `harran-belediyesi` | Harran Belediyesi | Şanlıurfa | İlçe | 0 | https://www.belediye.gov.tr/ |
| 129 | `karakopru-belediyesi` | Karaköprü Belediyesi | Şanlıurfa | İlçe | 0 | https://www.karakopru.bel.tr/icerik/2887/12/karakoprude-ilk-mobil-ruhsat-ekibiyle-is-yerlerine-yerinde-hizmet |
| 130 | `cizre-belediyesi` | Cizre Belediyesi | Şırnak | İlçe | 0 | https://www.cizre.bel.tr/Detay/cizre-belediye-baskanligindan-ihale-iptal-ilani.html<br>https://www.cizre.bel.tr/Detay/cizre-belediyesi-cekme-belgeli-araclarin-satis-ihale-ilani.html |
| 131 | `balkar-belediyesi` | Balkar Belediyesi | Adıyaman | Belde | 0 | https://www.balkar.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://www.balkar.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online-arsa-arazi-rayic-bedellerinizi-sorgulayabilir-ve |
| 132 | `beloren-belediyesi` | Belören Belediyesi | Adıyaman | Belde | 0 | https://www.beloren.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://www.beloren.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online-arsa-arazi-rayic-bedellerinizi-sorgulayabilir-ve |
| 133 | `komur-belediyesi` | Kömür Belediyesi | Adıyaman | Belde | 0 | https://www.komur.bel.tr/hizmetler/cenaze-islemleri/3/ |
| 134 | `sambayat-belediyesi` | Şambayat Belediyesi | Adıyaman | Belde | 0 | https://www.sambayat.bel.tr/hizmetler/cenaze-islemleri/17/ |
| 135 | `kilicarslan-belediyesi` | Kılıçarslan Belediyesi | Afyonkarahisar | Belde | 0 | https://www.kilicarslan.bel.tr/FotoGaleri/Sinanpaa-Kaymakam-Sayn-Emrah-ASLAN-n-ve-Belediye-Bakanmz-Sayn-Zlkarni-DAVAS-n--Beldemizdeki-Okullar-Ziyareti-10058 |
| 136 | `serban-belediyesi` | Serban Belediyesi | Afyonkarahisar | Belde | 0 | https://www.sinanpasa.gov.tr/koylere-hizmet-goturme-birligi<br>https://www.sinanpasa.gov.tr/tinaztepe-belediyesii |
| 137 | `aksaray-demirci-belediyesi` | Demirci Belediyesi | Aksaray | Belde | 0 | https://www.aksaraydemirci.bel.tr/haber/2026-model-yeni-kepcemiz-ile-hizmetinizdeyiz-yol-bakim-ve-onarim-calismalarimiz-devam-etmektedir<br>https://www.aksaraydemirci.bel.tr/haber/demirci-belediyesi-morg-ve-gasilhane-hizmetinizde |
| 138 | `gokcedere-belediyesi` | Gökçedere Belediyesi | Bayburt | Belde | 0 | https://online.siran.bel.tr/ebelediye/<br>https://www.gokcedere.bel.tr/ |
| 139 | `bayirkoy-belediyesi` | Bayırköy Belediyesi | Bilecik | Belde | 0 | https://www.bayirkoy.bel.tr/hizmetlerimiz/cenaze-hizmetleri<br>https://www.bayirkoy.bel.tr/hizmetlerimiz/evlendirme-hizmetleri |
| 140 | `sancak-belediyesi` | Sancak Belediyesi | Bingöl | Belde | 0 | https://www.sancak.bel.tr/haber/umraniye-de-sancak-icin-gonul-ve-hizmet-bulusmasi |
| 141 | `kavakbasi-belediyesi` | Kavakbaşı Belediyesi | Bitlis | Belde | 0 | https://www.kavakbasi.bel.tr/foto/belediye-hizmet-binası<br>https://www.kavakbasi.bel.tr/haber/kavakbaşı-belediyesi-nde-hizmet-iş-sendikası-ile-toplu-iş-sözleşmesi-protokolü-imzalandı |
| 142 | `yolalan-belediyesi` | Yolalan Belediyesi | Bitlis | Belde | 0 | https://giris.belediye.gov.tr/Login.aspx?IsApplicationRequest=true<br>https://www.yolalan.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online-arsa-arazi-rayic-bedellerinizi-sorgulayabilir-ve |
| 143 | `kircasalih-belediyesi` | Kırcasalih Belediyesi | Edirne | Belde | 0 | https://kircasalih.bel.tr/edirne-valiligi-koordinasyonunda-il-ozel-idaresi-ile-kircasalih-belediyesince-kurulan-ekip-tarafindan-beldemizdeki-dezenfekte-islemleri_193f.html |
| 144 | `yazikonak-belediyesi` | Yazıkonak Belediyesi | Elazığ | Belde | 0 | https://www.yazikonak.bel.tr/foto/millet-vekilimiz-sn-sermin-balik-ve-il-baskanimiz-sn-serefettin-yildirim-in-belde-tekilatimiz-ve-belediyemizi-ziyaretleri |
| 145 | `altinbasak-belediyesi` | Altınbaşak Belediyesi | Erzincan | Belde | 0 | https://www.altinbasak.bel.tr/haber/belediye-baskanimiz-engin-deniz-tunceli-nazimiye-belediyesini-ziyaret-etti.html<br>https://www.altinbasak.bel.tr/haber/belediye-caddesi-yeni-yuzuyle-hizmetinizde.html |
| 146 | `karabulduk-belediyesi` | Karabulduk Belediyesi | Giresun | Belde | 0 | https://www.kesap.gov.tr/kesap-kaymakamligi-koylere-hizmet-goturme-birligi-giresun-ili-kesap-ilcesi-karabulduk-belediyesi-cimento-alimi-ihale-ilani<br>https://www.kesap.gov.tr/kesap-kaymakamligi-koylere-hizmet-goturme-birligi-karabulduk-beldesi-kazangol-mevkii-tas-istinat-duvari-yapim-isi-ihale-ilani |
| 147 | `gumushane-bahceli-belediyesi` | Bahçeli Belediyesi | Gümüşhane | Belde | 0 | aynı portal başka belediyede de bulundu (nigde-bahceli-belediyesi); hangisinin olduğu ebelediye_adresleri.json'a elle ya |
| 148 | `deredolu-belediyesi` | Deredolu Belediyesi | Gümüşhane | Belde | 0 | https://www.deredolu.bel.tr/duyuru/duyuru/gumushane-ili-sahipsiz-hayvanlari-koruma-birligi-adina-kurulmasi-planlanan-birlige-belediyemizin-uye-olmasi-hakkinda<br>https://www.deredolu.bel.tr/duyuru/gumushane-ili-sahipsiz-hayvanlari-koruma-birligi-adina-kurulmasi-planlanan-birlige-belediyemizin-uye-olmasi-hakkinda |
| 149 | `balikoy-belediyesi` | Balıköy Belediyesi | Kütahya | Belde | 0 | https://www.balikoy.bel.tr/evlendirme-islemleri/ |
| 150 | `ozbag-belediyesi` | Özbağ Belediyesi | Kırşehir | Belde | 0 | https://www.ozbag.bel.tr/icerik/cenaze-hizmetleri |
| 151 | `duzkisla-belediyesi` | Düzkışla Belediyesi | Muş | Belde | 0 | https://www.haskoy.gov.tr/ilce-khgb-mudurlugu |
| 152 | `erentepe-belediyesi` | Erentepe Belediyesi | Muş | Belde | 0 | https://erentepe.bel.tr/haber/erentepe-belediyesi-kulturel-mirasa-sahip-cikiyor |
| 153 | `rustemgedik-belediyesi` | Rüstemgedik Belediyesi | Muş | Belde | 0 | https://www.rustemgedik.bel.tr/?pnum=16&pt=SU+ABONE+%C4%B0%C5%9ELEMLER%C4%B0 |
| 154 | `serinova-belediyesi` | Serinova Belediyesi | Muş | Belde | 0 | https://www.serinova.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://www.serinova.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online-arsa-arazi-rayic-bedellerinizi-sorgulayabilir-ve-daha-bircok-islemlerinizi |
| 155 | `uzgorur-belediyesi` | Uzgörür Belediyesi | Muş | Belde | 0 | https://www.uzgorur.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://www.uzgorur.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online-arsa-arazi-rayic-bedellerinizi-sorgulayabilir-ve |
| 156 | `gore-belediyesi` | Göre Belediyesi | Nevşehir | Belde | 0 | https://www.gore.bel.tr/haber/gore-belediye-baskani-ismail-guzel-e-hayirli-olsun-ziyaretleri-devam-ediyor-12<br>https://www.gore.bel.tr/haber/gore-belediye-baskanliginda-ilk-meclis-toplantisi-yapildi-11 |
| 157 | `karacasar-belediyesi` | Karacaşar Belediyesi | Nevşehir | Belde | 0 | https://www.gulsehir.gov.tr/kozakli-ilcesi-koylerine-hizmet-goturme-birliginin-kilitli-parke-tasi-yapimi-isi-ihalesi |
| 158 | `nevsehir-karapinar-belediyesi` | Karapınar Belediyesi | Nevşehir | Belde | 0 | https://www.nevsehirkarapinar.bel.tr/cenaze-islemleri |
| 159 | `nevsehir-sulusaray-belediyesi` | Sulusaray Belediyesi | Nevşehir | Belde | 0 | https://www.belediye.gov.tr/ |
| 160 | `tatlarin-belediyesi` | Tatlarin Belediyesi | Nevşehir | Belde | 0 | https://www.tatlarin.bel.tr/tr/hizmetler/cenaze-islemleri |
| 161 | `nigde-bahceli-belediyesi` | Bahçeli Belediyesi | Niğde | Belde | 0 | aynı portal başka belediyede de bulundu (gumushane-bahceli-belediyesi); hangisinin olduğu ebelediye_adresleri.json'a ell |
| 162 | `dundarli-belediyesi` | Dündarlı Belediyesi | Niğde | Belde | 0 | https://www.dundarli.bel.tr/hizmetler/cenaze-islemleri/3/ |
| 163 | `yesilgolcuk-belediyesi` | Yeşilgölcük Belediyesi | Niğde | Belde | 0 | https://yesilgolcuk.bel.tr/foto/belediye-hizmet-binasi.html<br>https://yesilgolcuk.bel.tr/haber/belediye-hizmet-binamiz-yenilendi.html |
| 164 | `mehmetli-belediyesi` | Mehmetli Belediyesi | Osmaniye | Belde | 0 | https://mehmetli.bel.tr/hizmetler/cenaze-islemleri/17/ |
| 165 | `yarbasi-belediyesi` | Yarbaşı Belediyesi | Osmaniye | Belde | 0 | https://www.yarbasi.bel.tr/sayfa/cenaze-hizmetleri |
| 166 | `rize-muradiye-belediyesi` | Muradiye Belediyesi | Rize | Belde | 0 | https://www.rizemuradiye.bel.tr/genel.asp?sayfalama=goster&id=60 |
| 167 | `serefiye-belediyesi` | Şerefiye Belediyesi | Sivas | Belde | 0 | https://www.zara.gov.tr/zara-koylere-hizmet-goturme-birligi |
| 168 | `gurcesme-belediyesi` | Gürçeşme Belediyesi | Tokat | Belde | 0 | https://www.gurcesme.bel.tr/haber/belediye-santiye-alani-eskidir-mahallesinde-hizmete-acildi<br>https://www.gurcesme.bel.tr/ilan/gurcesme-belediye-baskanligindan |
| 169 | `yazicik-belediyesi` | Yazıcık Belediyesi | Tokat | Belde | 0 | http://yazicik.ermabelediye.com.tr/ |
| 170 | `cevreli-belediyesi` | Çevreli Belediyesi | Tokat | Belde | 0 | https://www.belediye.gov.tr/ |
| 171 | `senyurt-belediyesi` | Şenyurt Belediyesi | Tokat | Belde | 0 | https://www.senyurt.bel.tr/video/senyurt-ta-degisim-her-kosede-eser-ve-hizmetle-devam-ediyor.html |
| 172 | `yozgat-dogankent-belediyesi` | Doğankent Belediyesi | Yozgat | Belde | 0 | https://yozgatdogankent.bel.tr/fotograflar/dogankent-belediye-baskanimiz-ulvi-akdemir-sorgun-belediye-baskanimiz-mustafa-erkut-ekinci-eymir-belediye-baskanimiz-sinan-yarar-mhp-il-genel-meclisi-uyelerimiz-osman-yesil-harun-meric-ve-mustafa-katranci-mhp-sorgun-ilce-baskanimiz-muaz-agan-mhp-ilce-baskan-yardimcimiz-himmet-altug-ulku-ocaklari-baskanimiz-oktay-kizil-ve-belediye-meclis-uyem/164 |
| 173 | `umutlu-belediyesi` | Umutlu Belediyesi | Yozgat | Belde | 0 | https://akdagmadeni.bel.tr/bilgi-edinme-s66.html |
| 174 | `bakacakkadi-belediyesi` | Bakacakkadı Belediyesi | Zonguldak | Belde | 0 | https://www.belsis.com.tr/ |
| 175 | `nebioglu-belediyesi` | Nebioğlu Belediyesi | Zonguldak | Belde | 0 | https://nebioglu.bel.tr/kurumsal/cenaze-islemleri |
| 176 | `saltukova-belediyesi` | Saltukova Belediyesi | Zonguldak | Belde | 0 | https://www.saltukova.bel.tr/galeri/baskan-gunes-turkiye-belediyeler-birligi-meclis-toplantisina-katildi/254/ |
| 177 | `terzialan-belediyesi` | Terzialan Belediyesi | Çanakkale | Belde | 0 | http://www.terzialan.bel.tr/index.php?modul=10_3&id=21<br>http://www.terzialan.bel.tr/index.php?modul=10_3&id=3 |
| 178 | `kalfat-belediyesi` | Kalfat Belediyesi | Çankırı | Belde | 0 | https://www.orta.gov.tr/ilce-koylere-hizmet-goturme-birligi2<br>https://www.orta.gov.tr/orta-yaylakent-belde-belediyesi |
| 179 | `karalar-belediyesi` | Karalar Belediyesi | Şırnak | Belde | 0 | https://karalar.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://karalar.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online-arsa-arazi-rayic-bedelleri |
| 180 | `kasrik-belediyesi` | Kasrik Belediyesi | Şırnak | Belde | 0 | https://www.kasrik.bel.tr/haber/belediyemiz-kent-bilgi-sistemi-ile-hizmetinizde<br>https://www.kasrik.bel.tr/haber/e-belediye-ile-online-borc-sorgulama-online-odeme-online |
| 181 | `kumcati-belediyesi` | Kumçatı Belediyesi | Şırnak | Belde | 0 | https://www.kumcati.bel.tr/detaylar.asp?id=925&kategori=Hizmetlerimiz |

## 3. Elle adres girmek çözmez (102)

Portal adresi zaten biliniyor; sorun bağlantı (zaman aşımı, HTTP hatası, büyük olasılıkla yurt dışı IP engeli) ya da JavaScript/robots.txt kısıtı. Bunlar için adres girmeyin.

| # | Kısa ad (JSON anahtarı) | Belediye | İl | Tür | e-Devlet hizmet |
|--:|---|---|---|---|--:|
| 1 | `bagcilar-belediyesi` | Bağcılar Belediyesi | İstanbul | İlçe | 43 |
| 2 | `edirne-belediyesi` | Edirne Belediyesi | Edirne | İl | 24 |
| 3 | `sisli-belediyesi` | Şişli Belediyesi | İstanbul | İlçe | 24 |
| 4 | `zeytinburnu-belediyesi` | Zeytinburnu Belediyesi | İstanbul | İlçe | 21 |
| 5 | `pendik-belediyesi` | Pendik Belediyesi | İstanbul | İlçe | 20 |
| 6 | `esenler-belediyesi` | Esenler Belediyesi | İstanbul | İlçe | 19 |
| 7 | `erzincan-belediyesi` | Erzincan Belediyesi | Erzincan | İl | 18 |
| 8 | `yuregir-belediyesi` | Yüreğir Belediyesi | Adana | İlçe | 18 |
| 9 | `corum-belediyesi` | Çorum Belediyesi | Çorum | İl | 17 |
| 10 | `kastamonu-belediyesi` | Kastamonu Belediyesi | Kastamonu | İl | 16 |
| 11 | `sivas-belediyesi` | Sivas Belediyesi | Sivas | İl | 16 |
| 12 | `yahsihan-belediyesi` | Yahşihan Belediyesi | Kırıkkale | İlçe | 16 |
| 13 | `haliliye-belediyesi` | Haliliye Belediyesi | Şanlıurfa | İlçe | 16 |
| 14 | `sirnak-belediyesi` | Şırnak Belediyesi | Şırnak | İl | 15 |
| 15 | `cekmekoy-belediyesi` | Çekmeköy Belediyesi | İstanbul | İlçe | 15 |
| 16 | `kocaeli-buyuksehir-belediyesi` | Kocaeli Büyükşehir Belediyesi | Kocaeli | Büyükşehir | 14 |
| 17 | `cukurova-belediyesi` | Çukurova Belediyesi | Adana | İlçe | 14 |
| 18 | `kecioren-belediyesi` | Keçiören Belediyesi | Ankara | İlçe | 14 |
| 19 | `can-belediyesi` | Çan Belediyesi | Çanakkale | İlçe | 14 |
| 20 | `karaburun-belediyesi` | Karaburun Belediyesi | İzmir | İlçe | 13 |
| 21 | `beytussebap-belediyesi` | Beytüşşebap Belediyesi | Şırnak | İlçe | 13 |
| 22 | `sancaktepe-belediyesi` | Sancaktepe Belediyesi | İstanbul | İlçe | 12 |
| 23 | `guzelbahce-belediyesi` | Güzelbahçe Belediyesi | İzmir | İlçe | 12 |
| 24 | `kahramanmaras-buyuksehir-belediyesi` | Kahramanmaraş Büyükşehir Belediyesi | Kahramanmaraş | Büyükşehir | 11 |
| 25 | `manisa-buyuksehir-belediyesi` | Manisa Büyükşehir Belediyesi | Manisa | Büyükşehir | 11 |
| 26 | `istanbul-buyuksehir-belediyesi` | İstanbul Büyükşehir Belediyesi | İstanbul | Büyükşehir | 11 |
| 27 | `toprakkale-belediyesi` | Toprakkale Belediyesi | Osmaniye | İlçe | 11 |
| 28 | `karabaglar-belediyesi` | Karabağlar Belediyesi | İzmir | İlçe | 11 |
| 29 | `konak-belediyesi` | Konak Belediyesi | İzmir | İlçe | 10 |
| 30 | `kozan-belediyesi` | Kozan Belediyesi | Adana | İlçe | 9 |
| 31 | `cay-belediyesi` | Çay Belediyesi | Afyonkarahisar | İlçe | 9 |
| 32 | `karacabey-belediyesi` | Karacabey Belediyesi | Bursa | İlçe | 9 |
| 33 | `antakya-belediyesi` | Antakya Belediyesi | Hatay | İlçe | 9 |
| 34 | `gaziemir-belediyesi` | Gaziemir Belediyesi | İzmir | İlçe | 9 |
| 35 | `ankara-buyuksehir-belediyesi` | Ankara Büyükşehir Belediyesi | Ankara | Büyükşehir | 8 |
| 36 | `antalya-buyuksehir-belediyesi` | Antalya Büyükşehir Belediyesi | Antalya | Büyükşehir | 8 |
| 37 | `malatya-buyuksehir-belediyesi` | Malatya Büyükşehir Belediyesi | Malatya | Büyükşehir | 8 |
| 38 | `odunpazari-belediyesi` | Odunpazarı Belediyesi | Eskişehir | İlçe | 8 |
| 39 | `beykoz-belediyesi` | Beykoz Belediyesi | İstanbul | İlçe | 8 |
| 40 | `torbali-belediyesi` | Torbalı Belediyesi | İzmir | İlçe | 8 |
| 41 | `ankara-golbasi-belediyesi` | Ankara Gölbaşı Belediyesi | Ankara | İlçe | 7 |
| 42 | `pamukkale-belediyesi` | Pamukkale Belediyesi | Denizli | İlçe | 7 |
| 43 | `arsuz-belediyesi` | Arsuz Belediyesi | Hatay | İlçe | 7 |
| 44 | `golcuk-belediyesi` | Gölcük Belediyesi | Kocaeli | İlçe | 7 |
| 45 | `izmit-belediyesi` | İzmit Belediyesi | Kocaeli | İlçe | 7 |
| 46 | `basaksehir-belediyesi` | Başakşehir Belediyesi | İstanbul | İlçe | 7 |
| 47 | `sultangazi-belediyesi` | Sultangazi Belediyesi | İstanbul | İlçe | 7 |
| 48 | `kucukkuyu-belediyesi` | Küçükkuyu Belediyesi | Çanakkale | Belde | 7 |
| 49 | `eskisehir-buyuksehir-belediyesi` | Eskişehir Büyükşehir Belediyesi | Eskişehir | Büyükşehir | 6 |
| 50 | `soke-belediyesi` | Söke Belediyesi | Aydın | İlçe | 6 |
| 51 | `karesi-belediyesi` | Karesi Belediyesi | Balıkesir | İlçe | 6 |
| 52 | `yakutiye-belediyesi` | Yakutiye Belediyesi | Erzurum | İlçe | 6 |
| 53 | `kemalpasa-belediyesi` | Kemalpaşa Belediyesi | İzmir | İlçe | 6 |
| 54 | `aydin-buyuksehir-belediyesi` | Aydın Büyükşehir Belediyesi | Aydın | Büyükşehir | 5 |
| 55 | `antalya-aksu-belediyesi` | Antalya Aksu Belediyesi | Antalya | İlçe | 5 |
| 56 | `kocarli-belediyesi` | Koçarlı Belediyesi | Aydın | İlçe | 5 |
| 57 | `orhangazi-belediyesi` | Orhangazi Belediyesi | Bursa | İlçe | 5 |
| 58 | `askale-belediyesi` | Aşkale Belediyesi | Erzurum | İlçe | 5 |
| 59 | `goksun-belediyesi` | Göksun Belediyesi | Kahramanmaraş | İlçe | 5 |
| 60 | `akhisar-belediyesi` | Akhisar Belediyesi | Manisa | İlçe | 5 |
| 61 | `dikili-belediyesi` | Dikili Belediyesi | İzmir | İlçe | 5 |
| 62 | `cigli-belediyesi` | Çiğli Belediyesi | İzmir | İlçe | 5 |
| 63 | `kalecik-belediyesi` | Kalecik Belediyesi | Ankara | İlçe | 4 |
| 64 | `manavgat-belediyesi` | Manavgat Belediyesi | Antalya | İlçe | 4 |
| 65 | `yayladagi-belediyesi` | Yayladağı Belediyesi | Hatay | İlçe | 4 |
| 66 | `dulkadiroglu-belediyesi` | Dulkadiroğlu Belediyesi | Kahramanmaraş | İlçe | 4 |
| 67 | `akyurt-belediyesi` | Akyurt Belediyesi | Ankara | İlçe | 2 |
| 68 | `dortyol-belediyesi` | Dörtyol Belediyesi | Hatay | İlçe | 1 |
| 69 | `ilgin-belediyesi` | Ilgın Belediyesi | Konya | İlçe | 1 |
| 70 | `sarigol-belediyesi` | Sarıgöl Belediyesi | Manisa | İlçe | 1 |
| 71 | `canakkale-ayvacik-belediyesi` | Çanakkale Ayvacık Belediyesi | Çanakkale | İlçe | 0 |
| 72 | `yumurtalik-belediyesi` | Yumurtalık Belediyesi | Adana | İlçe | 0 |
| 73 | `imamoglu-belediyesi` | İmamoğlu Belediyesi | Adana | İlçe | 0 |
| 74 | `sultandagi-belediyesi` | Sultandağı Belediyesi | Afyonkarahisar | İlçe | 0 |
| 75 | `aksaray-ortakoy-belediyesi` | Ortaköy Belediyesi | Aksaray | İlçe | 0 |
| 76 | `elmadag-belediyesi` | Elmadağ Belediyesi | Ankara | İlçe | 0 |
| 77 | `haymana-belediyesi` | Haymana Belediyesi | Ankara | İlçe | 0 |
| 78 | `sereflikochisar-belediyesi` | Şereflikoçhisar Belediyesi | Ankara | İlçe | 0 |
| 79 | `gole-belediyesi` | Göle Belediyesi | Ardahan | İlçe | 0 |
| 80 | `erdek-belediyesi` | Erdek Belediyesi | Balıkesir | İlçe | 0 |
| 81 | `gomec-belediyesi` | Gömeç Belediyesi | Balıkesir | İlçe | 0 |
| 82 | `gercus-belediyesi` | Gercüş Belediyesi | Batman | İlçe | 0 |
| 83 | `denizli-kale-belediyesi` | Kale Belediyesi | Denizli | İlçe | 0 |
| 84 | `saraykoy-belediyesi` | Sarayköy Belediyesi | Denizli | İlçe | 0 |
| 85 | `cameli-belediyesi` | Çameli Belediyesi | Denizli | İlçe | 0 |
| 86 | `oltu-belediyesi` | Oltu Belediyesi | Erzurum | İlçe | 0 |
| 87 | `ispir-belediyesi` | İspir Belediyesi | Erzurum | İlçe | 0 |
| 88 | `erzin-belediyesi` | Erzin Belediyesi | Hatay | İlçe | 0 |
| 89 | `doganhisar-belediyesi` | Doğanhisar Belediyesi | Konya | İlçe | 0 |
| 90 | `emirgazi-belediyesi` | Emirgazi Belediyesi | Konya | İlçe | 0 |
| 91 | `halkapinar-belediyesi` | Halkapınar Belediyesi | Konya | İlçe | 0 |
| 92 | `huyuk-belediyesi` | Hüyük Belediyesi | Konya | İlçe | 0 |
| 93 | `karapinar-belediyesi` | Karapınar Belediyesi | Konya | İlçe | 0 |
| 94 | `tuzlukcu-belediyesi` | Tuzlukçu Belediyesi | Konya | İlçe | 0 |
| 95 | `kirkagac-belediyesi` | Kırkağaç Belediyesi | Manisa | İlçe | 0 |
| 96 | `camliyayla-belediyesi` | Çamlıyayla Belediyesi | Mersin | İlçe | 0 |
| 97 | `altunhisar-belediyesi` | Altunhisar Belediyesi | Niğde | İlçe | 0 |
| 98 | `ulukisla-belediyesi` | Ulukışla Belediyesi | Niğde | İlçe | 0 |
| 99 | `bozcaada-belediyesi` | Bozcaada Belediyesi | Çanakkale | İlçe | 0 |
| 100 | `guclukonak-belediyesi` | Güçlükonak Belediyesi | Şırnak | İlçe | 0 |
| 101 | `inece-belediyesi` | İnece Belediyesi | Kırklareli | Belde | 0 |
| 102 | `turkmen-belediyesi` | Türkmen Belediyesi | Osmaniye | Belde | 0 |
