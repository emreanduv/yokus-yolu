// Yokuş Yolu: yokuştan haberler (G109; çekirdek bildirim-ortak.js)
BildirimOrtak.kur({
  urun: 'yokusyolu',
  dil: () => document.documentElement.lang === 'en' ? 'en' : 'tr',
  mesajlar: {
    tr: [
      ['Kapadokya’da sabah', 'Balonlar havalandı, vadi yolu boş. Motoru ısıtmanın tam vakti.'],
      ['Yayla yolu açıldı', 'Karadeniz’in yağmuru dindi, toprak yol kurudu. Yokuş seni bekliyor.'],
      ['Garajdan haber', 'Usta motoru elden geçirdi, lastikler yeni. Bir rekor denemesi?'],
      ['Altay’da kar eridi', 'Dağ geçidi açıldı. Zirveye giden yol bu hafta açık.'],
      ['Akçe kutusu doldu', 'Yolun kenarında parlayan bir şey var. İlk varan alır.'],
      ['Rüzgâr arkadan', 'Bugün yokuşlar biraz daha kolay. Yarım kalan bölüm seni bekliyor.'],
      ['Nemrut’ta gün doğumu', 'Taş başların arasından güneş yükseldi. Yol tırmanmaya hazır.']
    ],
    en: [
      ['Morning in Cappadocia', 'The balloons are up and the valley road is empty. Perfect time to warm up the engine.'],
      ['The highland road is open', 'The Black Sea rain has stopped and the dirt road is dry. The hill is waiting.'],
      ['News from the garage', 'The mechanic tuned the engine and fitted new tyres. Fancy a record run?'],
      ['Snow melted in the Altai', 'The mountain pass is open. The road to the summit is clear this week.'],
      ['A coin box by the road', 'Something shiny lies by the road. First to arrive takes it.'],
      ['Tailwind today', 'The climbs are a little easier today. Your unfinished stage is waiting.'],
      ['Sunrise at Nemrut', 'The sun rose between the stone heads. The road is ready to climb.']
    ]
  },
  ayarSatiri: '#sShare',
  silDugmesi: '#setErase',
  kayitAnahtari: /^yokusyolu_v1$/,
  renk: { zemin: '#1b1d22', yazi: '#f4f1ea', vurgu: '#f0b43a' }
});
if (window.Vitrin) /* Vitrin (P06): Diğer oyunlarımız */ Vitrin.kur({ urun: 'yokusyolu', dil: () => document.documentElement.lang === 'en' ? 'en' : 'tr', ayarSatiri: '#sShare', renk: { zemin: '#1b1d22', yazi: '#f4f1ea', vurgu: '#f0b43a' } });
