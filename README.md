# Oyun Merkezi

Bu proje, çeşitli klasik oyunları içeren bir oyun merkezi uygulamasıdır. Şu anda aşağıdaki oyunlar desteklenmektedir:

- Nim
- Mancala
- Dots and Boxes
- Connect Four
- Battleship

## Özellikler

- Tek oyunculu ve çok oyunculu modlar
- Yapay zeka desteği (farklı zorluk seviyeleri)
- Ağ üzerinden çok oyunculu oynama
- Modern ve kullanıcı dostu arayüz
- Skor sistemi
- Sohbet özelliği (çok oyunculu modda)

## Kurulum

1. Python 3.8 veya daha yüksek bir sürümü yükleyin.
2. Projeyi klonlayın:
   ```bash
   git clone https://github.com/kullanici/oyun-merkezi.git
   cd oyun-merkezi
   ```
3. Gerekli paketleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

## Kullanım

Uygulamayı başlatmak için:

```bash
python main.py
```

### Tek Oyunculu Mod

1. Ana menüden bir oyun seçin
2. "Tek Oyunculu" seçeneğini seçin
3. Zorluk seviyesini belirleyin
4. Oynamaya başlayın!

### Çok Oyunculu Mod

1. Ana menüden bir oyun seçin
2. "Çok Oyunculu" seçeneğini seçin
3. Sunucu başlatın veya mevcut bir sunucuya bağlanın
4. Oynamaya başlayın!

## Oyun Kuralları

### Nim
- Oyun başında her yığında belirli sayıda taş bulunur
- Her turda bir yığından en fazla 3 taş alabilirsiniz
- Son taşı alan oyuncu kazanır

### Mancala
- Her oyuncunun önünde 6 çukur ve bir hazne bulunur
- Her çukura 4 taş yerleştirilir
- Sıranızda bir çukurdaki tüm taşları alıp saat yönünde dağıtırsınız
- Son taşınız kendi haznenize düşerse tekrar oynama hakkı kazanırsınız
- Tüm taşlar bittiğinde en çok taşı olan oyuncu kazanır

### Dots and Boxes
- Noktalar arasına çizgi çizerek kareler oluşturun
- Bir kareyi tamamlayan oyuncu tekrar oynama hakkı kazanır
- En çok kareye sahip oyuncu kazanır

### Connect Four
- Sırayla renkli diskler bırakın
- Yatay, dikey veya çapraz olarak 4 diski birleştiren oyuncu kazanır

### Battleship
- Gemilerinizi yerleştirin
- Sırayla koordinat seçerek rakibin gemilerini vurmaya çalışın
- Tüm gemileri vuran oyuncu kazanır

## Katkıda Bulunma

1. Bu depoyu fork edin
2. Yeni bir özellik dalı oluşturun (`git checkout -b yeni-ozellik`)
3. Değişikliklerinizi commit edin (`git commit -am 'Yeni özellik: Açıklama'`)
4. Dalınıza push yapın (`git push origin yeni-ozellik`)
5. Bir Pull Request oluşturun

## Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Daha fazla bilgi için `LICENSE` dosyasına bakın. 