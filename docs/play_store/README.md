# Google Play hazırlık paketi (Welliddia)

Play Console'da hesap doğrulaması bitince bu dosyadaki metinler olduğu gibi yapıştırılır. ADR 0098 (TWA) ile birlikte okunur.
Hazırlanma: 2026-11-02. Canlı kontroller aynı gün yapıldı (aşağıda).

- Paket adı: `app.welliddia.tahmin`
- Geliştirici adı: Welliddia (kişisel hesap)
- Site: https://mac-tahmin-eight.vercel.app
- İletişim e-postası: veliparlak84@gmail.com

## 1. URL'ler

| Alan | Değer |
|---|---|
| Web sitesi | https://mac-tahmin-eight.vercel.app |
| Gizlilik politikası | https://mac-tahmin-eight.vercel.app/gizlilik |
| Kullanım koşulları | https://mac-tahmin-eight.vercel.app/kosullar |
| Hesap / veri silme | https://mac-tahmin-eight.vercel.app/hesap-silme (ADR 0099) |

## 2. Mağaza girişi

**Uygulama adı (30 karakter):** `Welliddia: Maç Tahminleri`

**Kısa açıklama (TR, 80 karakter):**
`Futbol maçları için istatistiksel olasılıklar, gol tahminleri ve başarı kaydı.`

**Short description (EN):**
`Statistical football match probabilities, goal forecasts and a public record.`

**Tam açıklama (TR):**

```
Welliddia, futbol maçları için istatistiksel olasılık bilgisi veren bir tahmin uygulamasıdır.

NELER VAR?
• Premier Lig, La Liga, Bundesliga, Serie A, Ligue 1 ve Süper Lig maçları
• UEFA Şampiyonlar Ligi, Avrupa Ligi ve Konferans Ligi
• Her maç için ev sahibi / beraberlik / deplasman olasılıkları
• Beklenen gol, en olası skor, 2.5 alt/üst ve karşılıklı gol olasılıkları
• Takım formu, son maçlar ve puan durumu
• Favori takımlar ve hızlı takım arama
• Model güveni: tahminin ne kadar belirsiz olduğu açıkça gösterilir

ŞEFFAF BAŞARI KAYDI
Yayınlanan her tahmin maçtan önce kilitlenir ve maç bitince gerçek sonuçla karşılaştırılır. İsabet oranları, güven aralıkları ve basit karşılaştırmalarla birlikte herkese açık gösterilir.

ÖNEMLİ
Welliddia bahis oynatmaz, bahis aracılığı yapmaz ve para kabul etmez. Gösterilen bilgiler istatistiksel modellerin olasılık hesaplarıdır; kesinlik veya kazanç garantisi değildir. Uygulama 18 yaş ve üzeri kullanıcılar içindir.

Misafir olarak hesap açmadan kullanabilirsin. Google ile giriş yaparsan favorilerin cihazlar arasında saklanır.
```

**Full description (EN):**

```
Welliddia gives statistical probabilities for football matches.

FEATURES
• Premier League, La Liga, Bundesliga, Serie A, Ligue 1 and the Turkish Süper Lig
• UEFA Champions League, Europa League and Conference League
• Home / draw / away probabilities for every match
• Expected goals, most likely score, over/under 2.5 and both-teams-to-score probabilities
• Team form, recent results and standings
• Favourite teams and quick team search
• Model confidence: uncertainty is shown openly

TRANSPARENT TRACK RECORD
Every published forecast is locked before kick-off and compared with the real result afterwards. Hit rates, confidence intervals and simple baselines are public.

IMPORTANT
Welliddia does not take bets, does not broker bets and does not accept money. The numbers are statistical probabilities, not certainties or a promise of winnings. The app is for users aged 18 and over.

You can use it as a guest without an account. Signing in with Google keeps your favourites across devices.
```

**Kategori:** Spor. **Etiketler:** Spor, Futbol.
**İletişim:** veliparlak84@gmail.com, web sitesi yukarıda.

## 3. Grafikler (`img/`)

| Dosya | Play alanı | Boyut |
|---|---|---|
| `icon_512.png` | Uygulama simgesi | 512x512, 32-bit PNG |
| `feature_graphic_1024x500.png` | Öne çıkan grafik | 1024x500 |
| `01_ana_sayfa.png` | Telefon ekran görüntüsü 1 | 1080x1920 |
| `02_mac_ozet.png` | Telefon ekran görüntüsü 2 | 1080x1920 |
| `03_marketler.png` | Telefon ekran görüntüsü 3 | 1080x1920 |
| `04_basari_kaydi.png` | Telefon ekran görüntüsü 4 | 1080x1920 |
| `05_lig.png` | Telefon ekran görüntüsü 5 | 1080x1920 |

Ekran görüntüleri 2026-11-02'de canlı siteden misafir oturumuyla alındı (360x640, ölçek 3). "Tavsiyeler" sayfası
bilerek eklenmedi (bkz. 9. bölüm).

## 4. Uygulama içeriği formları

**Reklamlar:** Hayır, uygulamada reklam yok.

**Uygulama erişimi:** "Tüm işlevler özel erişim olmadan kullanılabilir." Giriş ekranında "Misafir olarak devam et" düğmesi
her işlevi açar; Google girişi yalnızca favorileri hesaba bağlar.

**Hedef kitle ve içerik:** Hedef yaş grubu yalnızca **18 ve üzeri**. Çocuklara hitap etmiyor.

**Haber uygulaması:** Hayır. **COVID-19:** Hayır. **Resmi kurum:** Hayır. **Finansal özellikler:** Hiçbiri.
**Sağlık:** Hayır.

**İçerik derecelendirme anketi (IARC):**
- Kategori: "Referans, Haber veya Eğitim" değil; **"Tüm diğer uygulama türleri"** (oyun değil).
- Şiddet, cinsellik, küfür, uyuşturucu: Hayır.
- Kullanıcılar birbirleriyle iletişim kuruyor / içerik paylaşıyor mu: Hayır.
- Konum paylaşımı: Hayır.
- Dijital ürün satın alma: Hayır.
- **Kumar:** Gerçek parayla kumar: **Hayır**. Simüle kumar: **Hayır**. Kumarla ilgili içerik / referans soruluyorsa: **Evet** cevabı dürüst olandır (maç olasılıkları, piyasa oranlarından türetilen olasılıklar, "sorumlu oyun" uyarısı). Bu cevap yaş derecelendirmesini yükseltebilir; hedef kitle zaten 18+.

**Veri güvenliği (Data safety):** ayrıntılı soru-cevap aşağıda, bölüm 4a (ADR 0099, 2026-12-01).

**Hesap silme URL'si:** `https://mac-tahmin-eight.vercel.app/hesap-silme` (herkese açık; uygulamada / web'de / e-postayla
silme adımları, neyin silindiği, neyin kalabileceği).

## 4a. Data safety formu: soru-cevap (ADR 0099)

Play'in iki kavramı ayrıdır:
- **Toplama (collection):** verinin uygulamadan cihaz dışına, bize veya bizim adımıza çalışan bir hizmet sağlayıcıya gitmesi.
  Hizmet sağlayıcının (Vercel, Turso) bizim adımıza işlediği veri **toplanan** veri sayılır.
- **Paylaşma (sharing):** verinin üçüncü bir tarafa kendi amacı için aktarılması. Bizim adımıza işleyen hizmet sağlayıcıya
  aktarım **paylaşım sayılmaz**. Google ile girişte veri Google'dan bize gelir; biz Google'a kullanıcı verisi göndermeyiz.

| # | Form sorusu / veri türü | Cevap | Gerekçe ve kod referansı |
|---|---|---|---|
| 1 | Uygulama gerekli kullanıcı veri türlerini topluyor veya paylaşıyor mu? | **Evet** (topluyor) | `src/web/store.py` `users` ve `favorites` tabloları |
| 2 | Toplanan veriler aktarımda şifreleniyor mu? | **Evet** | Site yalnızca HTTPS; canlı yanıtta `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload` (2026-12-01); Turso bağlantısı yalnızca `https://` (`store.turso_endpoint`) |
| 3 | Kullanıcılar verilerinin silinmesini isteyebilir mi? | **Evet** | Profil > "Verilerimi sil" (`routes.py` `/hesabi-sil` -> `UserStore.delete_user`), `/hesap-silme`, e-posta |
| 4 | Kişisel bilgi > **Ad** | Toplanıyor · paylaşılmıyor · **isteğe bağlı** · geçici değil · amaç: **Hesap yönetimi** | Yalnızca Google ile girişte; `users.name`. Misafirde ad yok (`/giris/misafir` "Misafir" etiketi yazar) |
| 5 | Kişisel bilgi > **E-posta adresi** | Toplanıyor · paylaşılmıyor · **isteğe bağlı** · amaç: **Hesap yönetimi** | Yalnızca Google ile girişte; `users.email`. Çerezde yok (ADR 0099, `session.py`) |
| 6 | Kişisel bilgi > **Kullanıcı kimlikleri** | Toplanıyor · paylaşılmıyor · **zorunlu** · amaç: **Uygulama işlevselliği, Hesap yönetimi** | Her oturumun bir kimliği var: misafirde rastgele `guest:<hex>`, Google'da `google:<sub>`; `users.uid`, `favorites.uid`, oturum çerezi |
| 7 | Uygulama etkinliği > **Diğer işlemler** (favori takımlar) | Toplanıyor · paylaşılmıyor · **isteğe bağlı** · amaç: **Uygulama işlevselliği** | `favorites(uid, team_id, added_at)`; yalnızca takım, maç favorisi yok |
| 8 | Uygulama etkinliği > **Uygulama etkileşimleri** | **İşaretle (temkinli seçim)** · zorunlu · amaç: **Hesap yönetimi** | `users.created_at` ve `users.last_seen` (son giriş zamanı, yalnızca girişte yazılır). Sayfa gezinmesi kaydedilmez. Play bunu etkileşim saymayabilir; eksik beyan riskli olduğu için işaretlemek önerilir |
| 9 | Misafir kullanıcı verisi | 6 ve 7 numaralı satırlar kapsar | Ad/e-posta yok; 35 gün sonra otomatik silinir (`UserStore.purge_expired_guests`, `GUEST_RETENTION_DAYS`) |
| 10 | Konum (yaklaşık / kesin) | **Toplanmıyor** | Konum izni yok; IP'den konum çıkarılmaz. Vercel IP adresini barındırma kayıtlarında işler (gizlilik politikasında yazıyor); Play'in listesinde ayrı "IP adresi" türü yok. Belirsiz görürsen Play yardım sayfasına göre karar ver |
| 11 | Finans, sağlık, mesajlar, fotoğraf/video, ses, dosyalar, takvim, kişiler, web geçmişi, cihaz kimlikleri | **Toplanmıyor** | Kodda yok; AAB manifestinde tehlikeli izin yok (aşağı bkz.) |
| 12 | Uygulama bilgisi ve performansı (çökme, tanılama) | **Toplanmıyor** | Analitik/çökme SDK'sı yok; TWA yalnızca Chrome'u açar |
| 13 | Hizmet sağlayıcılarla veri | **Paylaşım değil**, toplama olarak beyan edildi | Vercel (barındırma, ABD `iad1`), Turso (veritabanı), Google (giriş). Hepsi bizim adımıza |
| 14 | Veriler üçüncü taraflarla paylaşılıyor mu? | **Hayır** | Satış, reklam ağı, analitik yok; veri kaynaklarına (football-data.org, openfootball, The Odds API, ESPN) kullanıcı verisi gitmiyor |
| 15 | Reklam | **Yok** | Reklam SDK'sı / ağı yok |
| 16 | Analitik | **Yok** | Analitik veya izleme çerezi yok (`sw.js` önbellek bile tutmuyor) |
| 17 | Android izinleri | **Yalnızca uygulamanın kendi iç izni** | Yüklenen AAB'nin manifestinde tek `uses-permission`: `app.welliddia.tahmin.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (androidx iç izni, kullanıcıya sorulmaz). Konum, kamera, rehber, depolama, bildirim yok |
| 18 | Hesap oluşturma | **Evet** (Google ile giriş kayıt oluşturur) | Bu yüzden silme URL'si zorunlu: `/hesap-silme` |
| 19 | Hesabı silmeden bazı verileri silme | **Hayır** (isteğe bağlı) | Favori tek tek kaldırılabilir ama ayrı bir "veri silme" akışı yok |
| 20 | Hedef kitle | **18 ve üzeri** | Giriş ekranı 18+ onayı, koşullar ve politika 18+ |
| 21 | Uygulama erişimi | **Tüm işlevler özel erişim olmadan kullanılabilir** | "Misafir olarak devam et" her şeyi açar; giriş bilgisi gerekmez |
| 22 | Bağımsız güvenlik incelemesi | **Hayır** | Yapılmadı |

## 5. Closed test

- Track: Kapalı test, sürüm `1.0.0` (versionCode 1), `.aab` = `android-build` iş akışının son başarılı çıktısı.
- Play App Signing: kabul et. İlk yüklemeden sonra **Uygulama bütünlüğü > Uygulama imzalama anahtarı sertifikası > SHA-256**
  değerini `configs/android/assetlinks.yaml` içindeki `play_app_signing` alanına yaz ve yeniden dağıt.
- Test kullanıcıları: en az 12 (öneri 15-20) Gmail adresi, 14 gün kesintisiz.

**Davet mesajı (WhatsApp / e-posta):**

```
Merhaba! Futbol maç tahmini uygulamam Welliddia'yı Google Play'de yayınlamadan önce test ediyorum.
Google, yayın için 12 kişinin uygulamayı 14 gün test etmesini istiyor. Bana yardım eder misin?

1) Gmail adresini bana yaz (seni test listesine ekleyeceğim).
2) Sana göndereceğim bağlantıyı Android telefonunda aç ve "Test kullanıcısı ol" de.
3) Uygulamayı Play Store'dan kur.
4) 14 gün boyunca uygulamayı silme; ara sıra açman yeterli.

Para, ödeme veya bahis yok; uygulama yalnızca istatistik gösteriyor. Teşekkürler!
```

## 6. Canlı kontroller (2026-11-02)

| URL | Sonuç |
|---|---|
| `/.well-known/assetlinks.json` | 200, `application/json`, yönlendirme yok; paket `app.welliddia.tahmin`, yalnızca upload key parmak izi |
| `/icon-512.png`, `/icon-maskable-512.png` | 200, `image/png` |
| `/manifest.webmanifest` | 200, `application/manifest+json` |
| `/gizlilik`, `/kosullar`, `/durum`, `/v1/health` | 200 |

Eksik: `play_app_signing` parmak izi (ilk yüklemeden sonra eklenecek).

## 7. Sahibin yapacakları (sırayla)

1. Kimlik ve adres doğrulamasının e-postasını bekle.
2. Telefon numarasını doğrula (SMS / arama kodu).
3. Uygulama oluştur (ad, Türkçe, Uygulama, Ücretsiz).
4. 2-4. bölümdeki metin ve görselleri yapıştır.
5. Kapalı test, `.aab` yükle, test kullanıcılarını ekle, bağlantıyı gönder.
6. SHA-256'yı ilet; `assetlinks.yaml` güncellenir.
7. 14 gün sonra üretime başvur.

## 8. Bilinen açıklar

- Gizlilik, koşullar ve hesap silme metinleri 2026-12-01'de koddan doğrulanarak son hâline getirildi (ADR 0099); "taslak"
  ibaresi kaldırıldı. Bir hukukçu tarafından gözden geçirilmedi; hukuki uygunluk iddia edilmiyor.
- Doğrulanamayanlar: Turso veritabanının bölgesi (sırrı yalnızca GitHub/Vercel'de) ve Vercel'in log saklama süresi
  (Vercel paneli). Politika bunları kesin bilgi olarak yazmıyor.
- KVKK: yurt dışına aktarım için hukuki dayanak (açık rıza / standart sözleşme) metinde belirtilmedi; hukukçuya sorulmalı.
- Giriş ekranında "Apple ile devam et" düğmesi web'de görünüyor ("henüz etkin değil"); Android uygulamasında gizlenir.

## 9. Politika riski: bahis içeriği

Uygulama bahis oynatmaz (ADR 0039), ama "Tavsiyeler" sekmesi ve maç sayfasındaki "Tavsiye" sekmesi seçim önerisi,
piyasa oranları ve "bahis" kelimesini içeriyor. Google Play'in gerçek parayla kumar politikası bahis ipuçları ve oran
içeriğine dikkatle bakar; bu durumda incelemenin reddetme ihtimali vardır. Bu Google'ın şu anki metniyle teyit edilmedi.
Uygulanan çözüm (ADR 0098 ek, 2026-11-02): Android uygulaması `/?app=android` ile açılır; uygulamada "Tavsiyeler" menüsü,
ana sayfadaki "Öne çıkan tavsiyeler", maç sayfasındaki "Tavsiye" sekmesi ve yapılandırılmamış Apple giriş düğmesi
gizlenir, `/tavsiyeler` ana sayfaya yönlenir. Web sitesi değişmez. Yeni başlangıç adresi için `.aab` yeniden üretilmeli.

### Politika denetimi (2026-12-01, canlı site, Android modu, misafir oturumu)

Android modunda (`/?app=android`, 412 px) gezildi: ana sayfa, ligler, maç sayfası (tüm sekmeler), profil ve bağlantılı sayfalar.

- **Görünmeyen:** "Tavsiyeler" menüsü, ana sayfadaki "Öne çıkan tavsiyeler", maç sayfasındaki "Tavsiye" sekmesi;
  `/tavsiyeler` ana sayfaya yönlenir. Dış bağlantı yok; bahis sitesine yönlendirme, kupon oluşturma, para yatırma yok.
- **Görünen (bahisle ilişkili):** "Marketler" sekmesi ve "Beraberlikte iade" market adı ("bahis iade sayılır" notu);
  oran verisi varsa Özet'te "Model ve piyasa" tablosu (komisyonu çıkarılmış piyasa olasılıkları); altbilgide
  "oran verisi The Odds API'den ... Gamble Responsibly. 18+"; `/hakkinda` sayfasında "bahis önerileri düşük güvenle
  sunulur" cümlesi ve "Sorumlu oyun" kartı; `/sunum` sayfasında "Bahis oranları (olasılığa çevrilir)".
- **Gizleme yalnızca CSS:** "Tavsiye" sekmesinin HTML'i uygulamaya yine gönderiliyor (o gün incelenen maçta oran verisi
  yoktu, bu yüzden "Stake ipucu" tablosu HTML'de de yoktu; oran varsa olur). Bu tek başına uyum kanıtı sayılmamalı.
- **Web sitesi:** mağaza kaydındaki web sitesi adresi bahis önerilerini ve "Stake ipucu" tablosunu açıkça gösteriyor;
  inceleme ekibi siteyi açabilir.

**Olası ret nedenleri (doğrulanmadı, Google'ın kararı):** (1) bahis ipucu / oran içeriği nedeniyle gerçek parayla
kumar politikası kapsamında değerlendirilme; (2) uygulama ile web arasında içerik farkı; (3) "Beraberlikte iade",
"Marketler", "Gamble Responsibly" gibi bahis terimleri; (4) içerik derecelendirmesinde kumar referansı cevabı.

**Sahibin kararı (önerilen sırayla):** (a) Play sürümü için bahis terimlerini ve tavsiye içeriğini sunucu tarafında
hiç üretmemek ve aynı kuralı web'e de uygulamak (en düşük risk); (b) mevcut hâliyle kapalı teste çıkıp incelemenin
geri bildirimini beklemek. Play politikasını atlatmaya yönelik bir mekanizma kurulmadı ve kurulmamalı.
