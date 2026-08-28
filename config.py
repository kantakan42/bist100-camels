# -*- coding: utf-8 -*-
"""
CAMELS Rating System Configuration
Contains ratio definitions, group weights, and benchmark thresholds.
"""

DEFAULT_GROUP_WEIGHTS = {
    'C': 0.20,
    'A': 0.30,
    'M': 0.10,
    'E': 0.10,
    'L': 0.10,
    'S': 0.20,
}

GROUP_NAMES = {
    'C': {'tr': 'Sermaye Yeterliliği', 'en': 'Capital Adequacy', 'desc': 'Banka özkaynaklarının riskleri karşılama kapasitesi', 'icon': '🛡️'},
    'A': {'tr': 'Aktif Kalitesi', 'en': 'Asset Quality', 'desc': 'Kredi portföyü sağlığı, donuk alacaklar ve karşılık yeterliliği', 'icon': '📊'},
    'M': {'tr': 'Yönetim Kalitesi', 'en': 'Management Quality', 'desc': 'Operasyonel verimlilik, personel ve şube üretkenliği', 'icon': '⚙️'},
    'E': {'tr': 'Karlılık', 'en': 'Earnings & Profitability', 'desc': 'Özsermaye ve aktif kârlılığı, marj ve maliyet yönetimi', 'icon': '💰'},
    'L': {'tr': 'Likidite', 'en': 'Liquidity', 'desc': 'Likit varlık gücü, kredi/mevduat oranı ve vade uyumsuzlukları', 'icon': '💧'},
    'S': {'tr': 'Piyasa Riskine Duyarlılık (Sensitivite)', 'en': 'Sensitivity to Market Risk', 'desc': 'Kur riski, kâr payı/faiz duyarlılığı ve menkul kıymet riski', 'icon': '🎯'}
}

RATIO_DEFINITIONS = {
    # -------------------------------------------------------------------------
    # 1. CAPITAL ADEQUACY (C) - 20%
    # -------------------------------------------------------------------------
    'C1': {
        'group': 'C',
        'code': 'C1',
        'name': 'Sermaye Yeterlilik Rasyosu (SYR / CAR)',
        'sub_weight': 0.35,
        'formula': 'Toplam Özkaynak / Toplam Risk Ağırlıklı Varlıklar (RWA)',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 18.0, 'good': 15.0, 'fair': 12.0, 'poor': 8.0},
        'description': 'Yasal asgari oran %8.0, hedef oran %12.0. Yüksek oran güçlü sermaye tamponunu gösterir.'
    },
    'C2': {
        'group': 'C',
        'code': 'C2',
        'name': 'Ana Sermaye Yeterlilik Oranı (Tier 1 Ratio)',
        'sub_weight': 0.25,
        'formula': 'Ana Sermaye (Tier 1) / RWA',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 15.0, 'good': 12.0, 'fair': 9.5, 'poor': 6.0},
        'description': 'Yasal asgari oran %6.0. Yüksek kaliteli sermayeyi gösterir.'
    },
    'C3': {
        'group': 'C',
        'code': 'C3',
        'name': 'Çekirdek Sermaye Yeterlilik Oranı (CET1 Ratio)',
        'sub_weight': 0.25,
        'formula': 'Çekirdek Sermaye (CET1) / RWA',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 14.0, 'good': 11.0, 'fair': 8.0, 'poor': 4.5},
        'description': 'Yasal asgari oran %4.5. En saf ve kayıp emici sermaye unsurunu temsil eder.'
    },
    'C4': {
        'group': 'C',
        'code': 'C4',
        'name': 'Kaldıraç Oranı (Leverage Ratio)',
        'sub_weight': 0.15,
        'formula': 'Ana Sermaye / Toplam Risk Tutarı (Bilanço İçi + Gayri Nakdi)',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 8.0, 'good': 6.0, 'fair': 4.5, 'poor': 3.0},
        'description': 'BDDK asgari kuralı %3.0. Risk ağırlıklarından bağımsız kaldıraç ölçüsüdür.'
    },

    # -------------------------------------------------------------------------
    # 2. ASSET QUALITY (A) - 30%
    # -------------------------------------------------------------------------
    'A1': {
        'group': 'A',
        'code': 'A1',
        'name': 'Özel Karşılıklar / Donuk Alacaklar (Brüt)',
        'sub_weight': 0.25,
        'formula': 'Aşama 3 Özel Karşılıklar / Donuk Alacaklar (Brüt NPL)',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 80.0, 'good': 70.0, 'fair': 55.0, 'poor': 40.0},
        'description': 'Takipteki kredilerin özel karşılıklarla karşılanma (coverage) oranıdır.'
    },
    'A2': {
        'group': 'A',
        'code': 'A2',
        'name': '(Donuk Alacaklar + Aktiften Silinen) / Toplam Nakdi Krediler',
        'sub_weight': 0.20,
        'formula': '(Brüt NPL + Aktiften Silinen Alacaklar) / Toplam Nakdi Krediler',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 2.0, 'good': 3.5, 'fair': 5.0, 'poor': 8.0},
        'description': 'Brüt takipteki kredi (NPL) oranı; aktiften silmeler eklenerek gerçek bozulma ölçülür.'
    },
    'A3': {
        'group': 'A',
        'code': 'A3',
        'name': 'Getirili Aktifler / Toplam Aktifler',
        'sub_weight': 0.10,
        'formula': 'Getirili Aktifler / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 90.0, 'good': 85.0, 'fair': 75.0, 'poor': 65.0},
        'description': 'Gelir üreten varlıkların toplam bilanço içindeki ağırlığı.'
    },
    'A4': {
        'group': 'A',
        'code': 'A4',
        'name': 'Grup Kredileri Oranı',
        'sub_weight': 0.05,
        'formula': 'Bağlı Ortaklık ve İştirak Kredileri / Toplam Krediler',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 0.5, 'good': 1.5, 'fair': 3.5, 'poor': 6.0},
        'description': 'İlişkili taraf ve grup şirketlerine açılan kredilerin yoğunlaşması.'
    },
    'A6': {
        'group': 'A',
        'code': 'A6',
        'name': 'Net Donuk Alacaklar / Ana Sermaye',
        'sub_weight': 0.20,
        'formula': '(Donuk Alacaklar - Özel Karşılıklar) / Ana Sermaye (Tier 1)',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 3.0, 'good': 6.0, 'fair': 12.0, 'poor': 20.0},
        'description': 'Karşılanmamış donuk alacakların ana sermayeyi aşındırma riski (Texas Ratio).'
    },
    'A7': {
        'group': 'A',
        'code': 'A7',
        'name': 'Yakın İzleme (Grup-2) / Toplam Nakdi Krediler',
        'sub_weight': 0.10,
        'formula': 'Aşama 2 Krediler / Toplam Nakdi Krediler',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 5.0, 'good': 8.0, 'fair': 12.0, 'poor': 18.0},
        'description': 'Kredi riski artmış ancak henüz temerrüde düşmemiş kredilerin oranı.'
    },
    'A8': {
        'group': 'A',
        'code': 'A8',
        'name': 'Yakın İzleme (Grup-2) / Çekirdek Sermaye',
        'sub_weight': 0.10,
        'formula': 'Aşama 2 Krediler / Çekirdek Sermaye (CET1)',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 30.0, 'good': 45.0, 'fair': 65.0, 'poor': 90.0},
        'description': 'Yakın izlemedeki potansiyel riskin çekirdek sermayeye oranı.'
    },

    # -------------------------------------------------------------------------
    # 3. MANAGEMENT QUALITY (M) - 10%
    # -------------------------------------------------------------------------
    'M1': {
        'group': 'M',
        'code': 'M1',
        'name': 'Yıllıklandırılmış Net Kâr / Personel Sayısı',
        'sub_weight': 0.05,
        'formula': 'Yıllıklandırılmış Net Kâr / Personel Sayısı',
        'unit': 'Bin TL/kişi',
        'better': 'higher',
        'benchmarks': {'excellent': 7000.0, 'good': 5000.0, 'fair': 3000.0, 'poor': 1500.0},
        'description': 'Kişi başı yıllık net kâr üretkenliği.'
    },
    'M2': {
        'group': 'M',
        'code': 'M2',
        'name': '(Aktif + G. Nakdi Krediler) / Personel Sayısı',
        'sub_weight': 0.05,
        'formula': '(Toplam Aktif + Gayri Nakdi Krediler) / Personel Sayısı',
        'unit': 'Bin TL/kişi',
        'better': 'higher',
        'benchmarks': {'excellent': 250000.0, 'good': 200000.0, 'fair': 140000.0, 'poor': 90000.0},
        'description': 'Personel başına yönetilen toplam aktif ve iş hacmi.'
    },
    'M3': {
        'group': 'M',
        'code': 'M3',
        'name': 'Net Kâr Payı Geliri / Kâr Payı Dışı Gider',
        'sub_weight': 0.20,
        'formula': 'Net Kâr Payı Geliri / Faaliyet Giderleri',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 180.0, 'good': 150.0, 'fair': 120.0, 'poor': 90.0},
        'description': 'Net çekirdek bankacılık gelirinin operasyonel giderleri karşılama gücü.'
    },
    'M4': {
        'group': 'M',
        'code': 'M4',
        'name': 'Kâr Payı Dışı Gider / Toplam Gelir (Cost-to-Income)',
        'sub_weight': 0.25,
        'formula': 'Faaliyet Giderleri / Toplam Faaliyet Gelirleri',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 32.0, 'good': 40.0, 'fair': 52.0, 'poor': 65.0},
        'description': 'Maliyet/Gelir verimlilik oranı; düşük olması operasyonel üstünlüğü gösterir.'
    },
    'M5': {
        'group': 'M',
        'code': 'M5',
        'name': '(Aktif + G. Nakdi Krediler) / Şube Sayısı',
        'sub_weight': 0.20,
        'formula': '(Toplam Aktif + Gayri Nakdi Krediler) / Şube Sayısı',
        'unit': 'Bin TL/şube',
        'better': 'higher',
        'benchmarks': {'excellent': 3500000.0, 'good': 2800000.0, 'fair': 2000000.0, 'poor': 1200000.0},
        'description': 'Şube başına yönetilen toplam iş büyüklüğü.'
    },
    'M6': {
        'group': 'M',
        'code': 'M6',
        'name': 'Faaliyet Gideri / Toplam Aktif',
        'sub_weight': 0.25,
        'formula': 'Yıllıklandırılmış Faaliyet Gideri / Toplam Aktif',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 2.5, 'good': 3.3, 'fair': 4.2, 'poor': 5.5},
        'description': 'Bilanço büyüklüğüne oranla operasyonel maliyet yükü.'
    },

    # -------------------------------------------------------------------------
    # 4. EARNINGS (E) - 10%
    # -------------------------------------------------------------------------
    'E1': {
        'group': 'E',
        'code': 'E1',
        'name': 'Yıllıklandırılmış Net Kâr / Özkaynak (ROAE)',
        'sub_weight': 0.1111,
        'formula': 'Yıllıklandırılmış Net Kâr / Özkaynaklar',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 35.0, 'good': 28.0, 'fair': 20.0, 'poor': 12.0},
        'description': 'Özsermaye Kârlılığı; hissedarların yatırdığı sermayenin getirisidir.'
    },
    'E2': {
        'group': 'E',
        'code': 'E2',
        'name': 'Yıllıklandırılmış Net Kâr / Aktif (ROAA)',
        'sub_weight': 0.1111,
        'formula': 'Yıllıklandırılmış Net Kâr / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 3.5, 'good': 2.8, 'fair': 1.8, 'poor': 1.0},
        'description': 'Aktif Kârlılığı; varlıkların kâr üretme verimliliğidir.'
    },
    'E3': {
        'group': 'E',
        'code': 'E3',
        'name': 'Kâr Payı Dışı Gelir / Kâr Payı Dışı Gider',
        'sub_weight': 0.1111,
        'formula': '(Komisyon + Ticari Kâr + Diğer Gelirler) / Faaliyet Giderleri',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 110.0, 'good': 90.0, 'fair': 70.0, 'poor': 50.0},
        'description': 'Komisyon ve faaliyet dışı gelirlerin operasyonel giderleri karşılama oranı.'
    },
    'E4': {
        'group': 'E',
        'code': 'E4',
        'name': 'Personel ve İdari Giderler / Toplam Gelir',
        'sub_weight': 0.1111,
        'formula': '(Personel + Diğer Faaliyet Giderleri) / Toplam Faaliyet Gelirleri',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 32.0, 'good': 40.0, 'fair': 50.0, 'poor': 62.0},
        'description': 'İdari ve personel harcamalarının gelir içindeki payı.'
    },
    'E5': {
        'group': 'E',
        'code': 'E5',
        'name': 'Kâr Payı Geliri / Getirili Aktifler (Asset Yield)',
        'sub_weight': 0.1111,
        'formula': 'Yıllıklandırılmış Kâr Payı Geliri / Getirili Aktifler',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 16.0, 'good': 13.5, 'fair': 11.0, 'poor': 8.0},
        'description': 'Getiri sağlayan aktiflerin brüt getiri oranı.'
    },
    'E6': {
        'group': 'E',
        'code': 'E6',
        'name': 'Kâr Payı Gideri / Maliyetli Pasifler (Cost of Funds)',
        'sub_weight': 0.1111,
        'formula': 'Yıllıklandırılmış Kâr Payı Gideri / Maliyetli Pasifler',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 7.5, 'good': 9.0, 'fair': 11.5, 'poor': 14.5},
        'description': 'Toplanan fon ve borçlanmaların ortalama fonlama maliyeti.'
    },
    'E7': {
        'group': 'E',
        'code': 'E7',
        'name': 'Yıllıklandırılmış Net Kâr / RWA (Return on RWA)',
        'sub_weight': 0.1111,
        'formula': 'Yıllıklandırılmış Net Kâr / Toplam Risk Ağırlıklı Varlıklar',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 5.5, 'good': 4.5, 'fair': 3.0, 'poor': 1.5},
        'description': 'Alınan risk başına yaratılan net kâr verimliliği.'
    },
    'E8': {
        'group': 'E',
        'code': 'E8',
        'name': 'Karşılık / Net Kâr',
        'sub_weight': 0.1111,
        'formula': 'Toplam Karşılık Giderleri / Dönem Net Kârı',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 40.0, 'good': 60.0, 'fair': 85.0, 'poor': 120.0},
        'description': 'Kredi karşılıklarının net kâra oranı; düşük olması kâr kalitesini gösterir.'
    },
    'E9': {
        'group': 'E',
        'code': 'E9',
        'name': 'Kâr Payı Gideri / Kâr Payı Geliri',
        'sub_weight': 0.1111,
        'formula': 'Kâr Payı Giderleri / Kâr Payı Gelirleri',
        'unit': '%',
        'better': 'lower',
        'benchmarks': {'excellent': 50.0, 'good': 60.0, 'fair': 70.0, 'poor': 82.0},
        'description': 'Kâr payı gelirinin ne kadarının fonlama maliyetine gittiği.'
    },

    # -------------------------------------------------------------------------
    # 5. SENSITIVITY TO MARKET RISK (S) - 20%
    # -------------------------------------------------------------------------
    'S1': {
        'group': 'S',
        'code': 'S1',
        'name': 'YP Aktifler / YP Pasifler (FX Match Ratio)',
        'sub_weight': 0.1667,
        'formula': 'Toplam YP Aktifler / Toplam YP Pasifler',
        'unit': '%',
        'better': 'target_100',
        'benchmarks': {'target': 100.0, 'tolerance': 5.0},
        'description': 'Döviz cinsi varlık ve yükümlülüklerin bilanço içi eşleşme oranı.'
    },
    'S2': {
        'group': 'S',
        'code': 'S2',
        'name': '(Kâr Payına Duyarlı Aktif - Pasif) / Getirili Aktifler',
        'sub_weight': 0.1667,
        'formula': 'Net Duyarlılık Açığı / Getirili Aktifler',
        'unit': '%',
        'better': 'target_0',
        'benchmarks': {'target': 0.0, 'tolerance': 10.0},
        'description': 'Kâr payı oran dalgalanmalarına karşı aktif-pasif duyarlılık farkı.'
    },
    'S3': {
        'group': 'S',
        'code': 'S3',
        'name': 'Net Döviz Pozisyonu / SYR. Özkaynaklar',
        'sub_weight': 0.1667,
        'formula': 'Net YP Genel Açık/Kapalı Pozisyon / Toplam SYR Özkaynak',
        'unit': '%',
        'better': 'target_0',
        'benchmarks': {'target': 0.0, 'tolerance': 5.0, 'limit': 20.0},
        'description': 'Yasal limit azami %20. Sıfıra yakın olması kur riskini minimize eder.'
    },
    'S4': {
        'group': 'S',
        'code': 'S4',
        'name': 'Kâr Payına Duyarlı Aktifler / Kâr Payına Duyarlı Pasifler',
        'sub_weight': 0.1667,
        'formula': 'Kâr Payına Duyarlı Aktif / Kâr Payına Duyarlı Pasif',
        'unit': '%',
        'better': 'target_100',
        'benchmarks': {'target': 100.0, 'tolerance': 10.0},
        'description': 'Kâr payına duyarlı aktif ve pasif kalemlerin oranı.'
    },
    'S5': {
        'group': 'S',
        'code': 'S5',
        'name': 'Net Kâr Payı Geliri / Toplam Aktif (Net Margin)',
        'sub_weight': 0.1667,
        'formula': 'Yıllıklandırılmış Net Kâr Payı Geliri / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 6.0, 'good': 4.8, 'fair': 3.5, 'poor': 2.0},
        'description': 'Aktif üzerinden üretilen net kâr payı marjı.'
    },
    'S6': {
        'group': 'S',
        'code': 'S6',
        'name': 'Menkul Kıymetler / Toplam Aktif',
        'sub_weight': 0.1667,
        'formula': 'Toplam Menkul Kıymet Portföyü / Toplam Aktif',
        'unit': '%',
        'better': 'target_balanced',
        'benchmarks': {'optimal_min': 12.0, 'optimal_max': 22.0},
        'description': 'Menkul kıymetlerin toplam aktif içindeki dengeli ağırlığı.'
    },

    # -------------------------------------------------------------------------
    # 6. LIQUIDITY (L) - 10%
    # -------------------------------------------------------------------------
    'L1': {
        'group': 'L',
        'code': 'L1',
        'name': 'Ana Likit Varlık / Toplam Aktif',
        'sub_weight': 0.20,
        'formula': '(Nakit + TCMB + Bankalar) / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 32.0, 'good': 25.0, 'fair': 18.0, 'poor': 12.0},
        'description': 'Birincil likit varlıkların bilançodaki payı.'
    },
    'L2': {
        'group': 'L',
        'code': 'L2',
        'name': 'Toplam Nakdi Kredi / Mevduat (Toplanan Fonlar)',
        'sub_weight': 0.20,
        'formula': 'Toplam Nakdi Krediler / Toplanan Fonlar (Mevduat)',
        'unit': '%',
        'better': 'target_balanced',
        'benchmarks': {'optimal_min': 65.0, 'optimal_max': 85.0, 'warning_high': 105.0},
        'description': 'Kredilerin mevduatla fonlanma oranı (LDR). %65-85 arası idealdir.'
    },
    'L3': {
        'group': 'L',
        'code': 'L3',
        'name': 'Likidite Açığı, Vadesiz / Toplam Aktif',
        'sub_weight': 0.06,
        'formula': 'Vadesiz Likidite Açığı / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': -15.0, 'good': -22.0, 'fair': -28.0, 'poor': -35.0},
        'description': 'Vadesiz fonların vadeli aktifleri fonlama açığı.'
    },
    'L4': {
        'group': 'L',
        'code': 'L4',
        'name': 'Likidite Açığı, 1 Aya Kadar / Toplam Aktif',
        'sub_weight': 0.05,
        'formula': '1 Aya Kadar Likidite Açığı / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 0.0, 'good': -5.0, 'fair': -10.0, 'poor': -15.0},
        'description': '1 aya kadar vadeli likidite uyumsuzluğu.'
    },
    'L5': {
        'group': 'L',
        'code': 'L5',
        'name': 'Likidite Açığı, 1-3 Ay / Toplam Aktif',
        'sub_weight': 0.04,
        'formula': '1-3 Ay Likidite Açığı / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 5.0, 'good': 2.0, 'fair': -2.0, 'poor': -8.0},
        'description': '1-3 aylık vadede likidite fazlası/açığı.'
    },
    'L6': {
        'group': 'L',
        'code': 'L6',
        'name': 'Likidite Açığı, 3-12 Ay / Toplam Aktif',
        'sub_weight': 0.04,
        'formula': '3-12 Ay Likidite Açığı / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 15.0, 'good': 10.0, 'fair': 5.0, 'poor': 0.0},
        'description': '3-12 aylık vadede likidite fazlası/açığı.'
    },
    'L7': {
        'group': 'L',
        'code': 'L7',
        'name': 'Likidite Açığı, 1-5 Yıl / Toplam Aktif',
        'sub_weight': 0.04,
        'formula': '1-5 Yıl Likidite Açığı / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 15.0, 'good': 10.0, 'fair': 5.0, 'poor': 0.0},
        'description': '1-5 yıllık vadede likidite fazlası/açığı.'
    },
    'L8': {
        'group': 'L',
        'code': 'L8',
        'name': 'Likidite Açığı, 5 Yıl ve Üzeri / Toplam Aktif',
        'sub_weight': 0.03,
        'formula': '5 Yıl ve Üzeri Likidite Açığı / Toplam Aktif',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 2.0, 'good': 0.5, 'fair': -2.0, 'poor': -5.0},
        'description': 'Uzun vadeli likidite uyumsuzluğu.'
    },
    'L9': {
        'group': 'L',
        'code': 'L9',
        'name': 'Likidite Açığı, Dağıtılmayan / Toplam Aktif',
        'sub_weight': 0.04,
        'formula': 'Dağıtılamayan Likidite Açığı / Toplam Aktif',
        'unit': '%',
        'better': 'target_balanced',
        'benchmarks': {'optimal_min': -10.0, 'optimal_max': -5.0},
        'description': 'Özkaynak ve karşılıklardan oluşan dağıtılamayan kısım.'
    },
    'L10': {
        'group': 'L',
        'code': 'L10',
        'name': 'Ana Likit Aktifler / Vadesiz Mevduat',
        'sub_weight': 0.15,
        'formula': 'Ana Likit Varlıklar / Vadesiz Toplanan Fonlar',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 75.0, 'good': 60.0, 'fair': 45.0, 'poor': 30.0},
        'description': 'Vadesiz mevduat çıkışlarını anında karşılama kapasitesi.'
    },
    'L11': {
        'group': 'L',
        'code': 'L11',
        'name': 'Ana Likit Aktifler / Yabancı Kaynaklar',
        'sub_weight': 0.15,
        'formula': 'Ana Likit Varlıklar / Toplam Yükümlülükler',
        'unit': '%',
        'better': 'higher',
        'benchmarks': {'excellent': 35.0, 'good': 28.0, 'fair': 20.0, 'poor': 12.0},
        'description': 'Tüm dış kaynaklara karşı birincil likidite güvencesi.'
    }
}

CAMEL_RATING_SCALE = [
    {'rating': 1, 'label_tr': '1 - Güçlü (Strong)', 'label_en': 'Strong', 'min_score': 80.0, 'max_score': 100.0, 'color': '#10B981', 'badge': '🟢 1 - Güçlü', 'desc': 'Mükemmel finansal bünye, güçlü sermaye ve asgari risk düzeyi.'},
    {'rating': 2, 'label_tr': '2 - Tatmin Edici (Satisfactory)', 'label_en': 'Satisfactory', 'min_score': 65.0, 'max_score': 79.99, 'color': '#3B82F6', 'badge': '🔵 2 - Tatmin Edici', 'desc': 'Sağlıklı temel rasyolar, kontrol edilebilir ve yönetilebilir risk profili.'},
    {'rating': 3, 'label_tr': '3 - Orta / İzlenmeli (Fair)', 'label_en': 'Fair', 'min_score': 50.0, 'max_score': 64.99, 'color': '#F59E0B', 'badge': '🟡 3 - Orta / İzlenmeli', 'desc': 'Bazı alanlarda zayıflıklar mevcut, yakın izleme gerektirir.'},
    {'rating': 4, 'label_tr': '4 - Zayıf / Kırılgan (Marginal)', 'label_en': 'Marginal', 'min_score': 35.0, 'max_score': 49.99, 'color': '#F97316', 'badge': '🟠 4 - Zayıf', 'desc': 'Ciddi risk unsurları ve sermaye/aktif kalitesi baskısı.'},
    {'rating': 5, 'label_tr': '5 - Kritik (Unsatisfactory)', 'label_en': 'Unsatisfactory', 'min_score': 0.0, 'max_score': 34.99, 'color': '#EF4444', 'badge': '🔴 5 - Kritik', 'desc': 'Acil finansal ve yönetsel tedbir gerektiren kritik durum.'}
]
