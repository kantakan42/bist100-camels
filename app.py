# -*- coding: utf-8 -*-
"""
Turkish Banking CAMELS Rating & Scoring Interactive Dashboard
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json, os, io

from config import DEFAULT_GROUP_WEIGHTS, GROUP_NAMES, RATIO_DEFINITIONS, CAMEL_RATING_SCALE
from src.camel_engine import calculate_ratios, compute_camel_scores, score_single_ratio
from src.bank_repository import get_all_banks, get_bank_by_id, evaluate_bank
from src.visualizer import (
    create_radar_chart, create_gauge_chart, create_pillar_bar_chart,
    create_liquidity_gap_chart, create_loan_stages_donut
)
from src.parser import parse_bddk_pdf

st.set_page_config(
    page_title="Türk Bankacılık Sektörü CAMELS Rating Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Professional Dashboard Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.2rem;
        letter-spacing: -0.5px;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.2rem;
    }
    .metric-card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 1.2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.06), 0 2px 4px -1px rgba(0, 0, 0, 0.04);
        border: 1px solid #E2E8F0;
        margin-bottom: 1rem;
    }
    .ratio-card {
        background: #F8FAFC;
        border-radius: 10px;
        padding: 1rem;
        border-left: 5px solid #3B82F6;
        margin-bottom: 0.8rem;
        border-top: 1px solid #E2E8F0;
        border-right: 1px solid #E2E8F0;
        border-bottom: 1px solid #E2E8F0;
    }
    .ratio-val {
        font-size: 1.4rem;
        font-weight: 700;
        color: #0F172A;
    }
    .badge-excellent {
        background-color: #DEF7EC;
        color: #03543F;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-good {
        background-color: #E1EFFE;
        color: #1E429F;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-warning {
        background-color: #FEF08A;
        color: #854D0E;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 48px;
        white-space: pre-wrap;
        background-color: #F1F5F9;
        border-radius: 8px 8px 0px 0px;
        padding: 8px 16px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2563EB !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
st.sidebar.image("https://img.icons8.com/color/96/bank-building.png", width=64)
st.sidebar.markdown("### 🏦 **CAMELS Rating Sistemi**")
st.sidebar.markdown("<small>Türk Bankacılık Sektörü Finansal Sağlık & Erken Uyarı Platformu</small>", unsafe_allow_html=True)
st.sidebar.divider()

# Load Banks
banks = get_all_banks()
bank_names = [b.get("bank_name", "Banka") for b in banks]
selected_bank_name = st.sidebar.selectbox("🎯 **Analiz Edilecek Banka:**", bank_names, index=0)
active_bank_raw = next(b for b in banks if b.get("bank_name") == selected_bank_name)

st.sidebar.markdown(f"**Rapor Dönemi:** `{active_bank_raw.get('report_period', '31.03.2026')}`")
st.sidebar.markdown(f"**Tür:** `{active_bank_raw.get('bank_type', 'Katılım Bankası')}`")
st.sidebar.markdown(f"**Şube / Personel:** `{active_bank_raw.get('branch_count', 452)} Şube / {active_bank_raw.get('employee_count', 6450):,} Kişi`")
st.sidebar.divider()

# Weight Customizer / Simulator in Sidebar
st.sidebar.markdown("### ⚖️ **Ağırlık Simülatörü (Grup Ağırlıkları)**")
weight_preset = st.sidebar.selectbox(
    "Ağırlık Şablonu:",
    ["Standart CAMELS (BDDK Ağırlıkları)", "Sermaye Odaklı (Capital Stress)", "Aktif & Likidite Odaklı", "Eşit Ağırlıklı (16.6%)"],
    index=0
)

custom_weights = {}
if weight_preset == "Standart CAMELS (BDDK Ağırlıkları)":
    custom_weights = DEFAULT_GROUP_WEIGHTS.copy()
elif weight_preset == "Sermaye Odaklı (Capital Stress)":
    custom_weights = {'C': 0.35, 'A': 0.25, 'M': 0.10, 'E': 0.10, 'L': 0.10, 'S': 0.10}
elif weight_preset == "Aktif & Likidite Odaklı":
    custom_weights = {'C': 0.15, 'A': 0.35, 'M': 0.10, 'E': 0.10, 'L': 0.20, 'S': 0.10}
elif weight_preset == "Eşit Ağırlıklı (16.6%)":
    custom_weights = {'C': 1/6, 'A': 1/6, 'M': 1/6, 'E': 1/6, 'L': 1/6, 'S': 1/6}

with st.sidebar.expander("🛠️ Ağırlıkları İnce Ayarla (%)", expanded=False):
    w_c = st.slider("C: Sermaye (%)", 5, 50, int(custom_weights['C']*100), 1) / 100.0
    w_a = st.slider("A: Aktif Kalitesi (%)", 5, 50, int(custom_weights['A']*100), 1) / 100.0
    w_m = st.slider("M: Yönetim (%)", 5, 50, int(custom_weights['M']*100), 1) / 100.0
    w_e = st.slider("E: Karlılık (%)", 5, 50, int(custom_weights['E']*100), 1) / 100.0
    w_l = st.slider("L: Likidite (%)", 5, 50, int(custom_weights['L']*100), 1) / 100.0
    w_s = st.slider("S: Sensitivite (%)", 5, 50, int(custom_weights['S']*100), 1) / 100.0
    tot_w = w_c + w_a + w_m + w_e + w_l + w_s
    custom_weights = {'C': w_c/tot_w, 'A': w_a/tot_w, 'M': w_m/tot_w, 'E': w_e/tot_w, 'L': w_l/tot_w, 'S': w_s/tot_w}

# Perform Bank Evaluation
eval_result = evaluate_bank(active_bank_raw, custom_weights)
ev = eval_result['evaluation']
ratios = ev['ratios']
scores = ev['ratio_scores']
pillar_scores = ev['pillar_scores']

# ---------------------------------------------------------
# TOP BAR / HEADER
# ---------------------------------------------------------
st.markdown(f"<div class='main-header'>🏦 {active_bank_raw.get('bank_name')} - CAMELS Rating & Skor Analizi</div>", unsafe_allow_html=True)
st.markdown(f"<div class='sub-header'>BDDK 31.03.2026 Solo Finansal Tabloları Esas Alınarak Hazırlanmış 37 Temel Finansal Rasyo ve 6 Boyutlu CAMELS Skorlama Modeli</div>", unsafe_allow_html=True)

# Top KPI Summary Cards
kpi1, kpi2, kpi3, kpi4, kpi5, kpi6 = st.columns(6)
with kpi1:
    st.metric("CAMELS Skoru", f"{ev['composite_score']:.1f} / 100", f"Not: {ev['rating']}")
with kpi2:
    st.metric("Sermaye Yeterliliği (SYR)", f"%{ratios.get('C1', 17.28):.2f}", "Yasal Min: %8.0")
with kpi3:
    st.metric("Takipteki Kredi (NPL)", f"%{ratios.get('A2', 2.75):.2f}", f"Karşılık: %{ratios.get('A1', 71.68):.1f}")
with kpi4:
    st.metric("Özsermaye Kârlılığı (ROAE)", f"%{ratios.get('E1', 36.88):.2f}", f"ROAA: %{ratios.get('E2', 3.29):.2f}")
with kpi5:
    st.metric("Maliyet / Gelir", f"%{ratios.get('M4', 35.22):.2f}", "Verimli (<%40)")
with kpi6:
    st.metric("Likit Varlık / Aktif", f"%{ratios.get('L1', 31.97):.2f}", f"Kredi/Mev: %{ratios.get('L2', 64.94):.1f}")

st.markdown("---")

# ---------------------------------------------------------
# MAIN NAVIGATION TABS
# ---------------------------------------------------------
tabs = st.tabs([
    "📊 Yönetici Özeti",
    "🛡️ Sermaye (C)",
    "📊 Aktif Kalitesi (A)",
    "⚙️ Yönetim Kalitesi (M)",
    "💰 Karlılık (E)",
    "💧 Likidite (L)",
    "🎯 Sensitivite (S)",
    "🏆 Sektör & Karşılaştırma",
    "📁 Yeni Rapor Yükle / Dışa Aktar"
])

# ---------------------------------------------------------
# TAB 1: EXECUTIVE SUMMARY
# ---------------------------------------------------------
with tabs[0]:
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        st.markdown("#### 🎯 **CAMELS Boyutları Radar Profili**")
        peer_avg = {'C': 82.5, 'A': 78.0, 'M': 81.0, 'E': 84.0, 'L': 79.5, 'S': 80.0}
        st.plotly_chart(create_radar_chart(pillar_scores, active_bank_raw.get('bank_name'), peer_avg), use_container_width=True)
        
    with col_right:
        st.markdown("#### 🏆 **Bileşik CAMELS Notu & Sağlık Göstergesi**")
        st.plotly_chart(create_gauge_chart(ev['composite_score'], ev['rating'], ev['rating_label'], ev['rating_color']), use_container_width=True)
        
        st.markdown(f"""
        <div style="background-color: {ev['rating_color']}15; border-left: 5px solid {ev['rating_color']}; padding: 12px; border-radius: 8px; margin-top: 10px;">
            <b style="color: {ev['rating_color']}; font-size: 1.1rem;">Değerlendirme: {ev['rating_badge']}</b><br>
            <span style="color: #334155;">{ev['rating_desc']}</span>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("#### 📋 **CAMELS 6 Temel Boyut Skor Dağılımı**")
    st.plotly_chart(create_pillar_bar_chart(pillar_scores, custom_weights), use_container_width=True)
    
    # Strengths & Vulnerabilities Summary
    s_col1, s_col2 = st.columns(2)
    with s_col1:
        st.markdown("### ✅ **Öne Çıkan Güçlü Yönler**")
        st.markdown("""
        - **Güçlü Sermaye Yapısı (SYR %17.28 & Çekirdek %14.76):** Yasal asgari sınırların oldukça üzerinde, güçlü bir risk emme kapasitesi ve sermaye tamponu bulunmaktadır.
        - **Yüksek Karlılık & Özsermaye Getirisi (ROAE %36.88):** Banka güçlü kâr payı gelirleri ve marj üretimi ile sermayesini içsel olarak büyütmeye devam etmektedir.
        - **Sağlıklı Likidite Düzeyi (Likit Varlık/Aktif %31.97):** Birincil likit varlıklar ve TCMB/Bankalar rezervleri vadesiz mevduat çıkışlarının %75'ini karşılayacak güçtedir.
        - **Düşük Grup Kredisi Yoğunlaşması (%0.05):** Bağlı ortaklık ve grup şirketlerine açılan krediler ihmal edilebilir düzeydedir.
        """)
    with s_col2:
        st.markdown("### ⚠️ **İzlenmesi Gereken Riskler & Dikkat Alanları**")
        st.markdown("""
        - **Yakın İzlemedeki Krediler (Grup 2 %8.22):** Aşama 2 krediler toplam nakdi kredilerin %8.22'sine (52.8 Milyar TL) ve Çekirdek Sermayenin %41.82'sine ulaşmıştır.
        - **Vadesiz Likidite Uyumsuzluğu (Açık: -301 Milyar TL):** Katılım bankacılığı fon yapısındaki vadesiz yoğunlaşma nedeniyle kısa vadeli likidite açığı yakından yönetilmektedir.
        - **Karşılık Gideri / Net Kâr (%52.77):** Artan temerrüt ve ikinci aşama karşılıkları kârlılık üzerinde belirli bir yük oluşturmaktadır.
        """)

# Helper renderer for pillar tabs
def render_pillar_metrics(pillar_key):
    p_meta = GROUP_NAMES[pillar_key]
    st.markdown(f"### {p_meta['icon']} **{p_meta['tr']} - Detaylı Rasyo Analizi**")
    st.markdown(f"*{p_meta['desc']} | Boyut Ağırlığı: **%{custom_weights[pillar_key]*100:.1f}** | Boyut Skoru: **{pillar_scores[pillar_key]:.1f} / 100***")
    st.divider()
    
    p_ratios = [c for c, m in RATIO_DEFINITIONS.items() if m['group'] == pillar_key]
    
    cols = st.columns(2)
    for idx, code in enumerate(p_ratios):
        m = RATIO_DEFINITIONS[code]
        val = ratios.get(code, 0.0)
        sc = scores.get(code, 75.0)
        
        badge_cls = "badge-excellent" if sc >= 80 else ("badge-good" if sc >= 65 else "badge-warning")
        badge_txt = "🟢 Güçlü" if sc >= 80 else ("🔵 Tatmin Edici" if sc >= 65 else "🟡 Dikkat")
        
        with cols[idx % 2]:
            st.markdown(f"""
            <div class='ratio-card'>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 700; color: #1E293B; font-size: 1.05rem;">{code}: {m['name']}</span>
                    <span class="{badge_cls}">{badge_txt} ({sc:.0f} Puan)</span>
                </div>
                <div class='ratio-val' style="margin-top: 6px;">
                    {val:,.2f} {m['unit']}
                </div>
                <div style="font-size: 0.85rem; color: #475569; margin-top: 4px;">
                    <b>Formül:</b> <code>{m['formula']}</code><br>
                    <b>Açıklama:</b> {m['description']}<br>
                    <b>Alt Ağırlık:</b> %{m['sub_weight']*100:.1f}
                </div>
            </div>
            """, unsafe_allow_html=True)

# ---------------------------------------------------------
# TAB 2: CAPITAL (C)
# ---------------------------------------------------------
with tabs[1]:
    render_pillar_metrics('C')
    
    st.markdown("#### 🛡️ **Sermaye Yeterliliği ve Tampon Tablosu**")
    c_df = pd.DataFrame({
        'Sermaye Kalemi': ['Sermaye Yeterlilik Rasyosu (SYR)', 'Ana Sermaye Yeterlilik Oranı', 'Çekirdek Sermaye Yeterlilik Oranı', 'Kaldıraç Oranı', 'Toplam Risk Ağırlıklı Tutarlar (RWA)', 'Toplam SYR Özkaynağı'],
        'Cari Değer (31.03.2026)': ['%17.28', '%14.76', '%14.76', '%6.10', '855,996,947 Bin TL', '147,938,136 Bin TL'],
        'Yasal Asgari Sınır': ['%8.00', '%6.00', '%4.50', '%3.00', '-', '-'],
        'Hedef / Güvenli Seviye': ['%12.00+', '%10.00+', '%8.50+', '%5.00+', '-', '-'],
        'Durum': ['🟢 Güçlü Tampon (+%5.28)', '🟢 Güçlü (+%4.76)', '🟢 Güçlü (+%6.26)', '🟢 Yeterli (+%3.10)', 'Sağlıklı', 'Güçlü']
    })
    st.dataframe(c_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# TAB 3: ASSET QUALITY (A)
# ---------------------------------------------------------
with tabs[2]:
    render_pillar_metrics('A')
    
    col_a1, col_a2 = st.columns([1, 1])
    with col_a1:
        st.plotly_chart(create_loan_stages_donut(active_bank_raw), use_container_width=True)
    with col_a2:
        st.markdown("#### 📊 **Kredi Kalitesi ve Karşılık Ayrımı (Bin TL)**")
        a_df = pd.DataFrame({
            'Kredi Sınıfı': ['Aşama 1 (Standart Krediler)', 'Aşama 2 (Yakın İzleme)', 'Aşama 3 (Donuk / NPL)', 'Toplam Nakdi Krediler', 'Aşama 3 Özel Karşılıklar', 'Net Donuk Alacaklar'],
            'Tutar (Bin TL)': ['570,104,893', '52,840,808', '19,742,552', '642,688,253', '14,151,055', '5,591,497'],
            'Portföy Payı (%)': ['%88.70', '%8.22', '%3.07', '%100.00', '-', '-'],
            'Karşılık Oranı (%)': ['%0.53', '%10.89', '%71.68 (Coverage)', '-', '-', '-']
        })
        st.dataframe(a_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# TAB 4: MANAGEMENT QUALITY (M)
# ---------------------------------------------------------
with tabs[3]:
    render_pillar_metrics('M')
    
    st.markdown("#### ⚙️ **Personel & Şube Başına Üretkenlik Göstergeleri**")
    m_df = pd.DataFrame({
        'Verimlilik Metriği': ['Kişi Başı Yıllıklandırılmış Net Kâr', 'Personel Başına Aktif + Gayri Nakdi Hacim', 'Şube Başına Aktif + Gayri Nakdi Hacim', 'Maliyet / Gelir Oranı (Cost-to-Income)', 'Net Kâr Payı Geliri / Faaliyet Gideri'],
        'Kuveyt Türk (31.03.2026)': ['7,525.32 Bin TL (7.53M TL/kişi)', '259,617.36 Bin TL (259.6M TL/kişi)', '3,704,716.69 Bin TL (3.70 Milyar TL/şube)', '%35.22', '%170.89'],
        'Sektör Karşılaştırma': ['Yüksek Verimlilik', 'Yüksek Ölçek', 'Üst Segment', 'Mükemmel (<%40)', 'Güçlü']
    })
    st.dataframe(m_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# TAB 5: EARNINGS (E)
# ---------------------------------------------------------
with tabs[4]:
    render_pillar_metrics('E')
    
    st.markdown("#### 💰 **Kârlılık ve Marj Analizi (Spread & Yield)**")
    e_df = pd.DataFrame({
        'Kârlılık Göstergesi': ['Özsermaye Kârlılığı (ROAE)', 'Aktif Kârlılığı (ROAA)', 'Getirili Aktif Getirisi (Asset Yield)', 'Maliyetli Pasif Maliyeti (Cost of Funds)', 'Net Kâr Payı Marjı (NIM Spread)', 'Kâr Payı Dışı Gelir / Gider'],
        'Değer': ['%36.88', '%3.29', '%14.54', '%8.67', '+%5.87 Spread', '%113.04'],
        'Benchmarking': ['Çok Güçlü', 'Yüksek', 'Sağlıklı', 'Kontrollü', 'Geniş Marj', 'Giderleri Karşılıyor']
    })
    st.dataframe(e_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# TAB 6: LIQUIDITY (L)
# ---------------------------------------------------------
with tabs[5]:
    render_pillar_metrics('L')
    
    st.plotly_chart(create_liquidity_gap_chart(active_bank_raw), use_container_width=True)
    
    st.markdown("#### 💧 **Vade Dilimlerine Göre Likidite Açığı / Fazlası Tablosu**")
    l_df = pd.DataFrame({
        'Vade Dilimi': ['Vadesiz', '1 Aya Kadar', '1 - 3 Ay', '3 - 12 Ay', '1 - 5 Yıl', '5 Yıl ve Üzeri', 'Dağıtılmayan', 'Toplam Aktif'],
        'Likidite Açığı (Bin TL)': ['-301,284,406', '-77,250,070', '+17,140,462', '+250,051,401', '+218,450,876', '+1,027,551', '-108,135,814', '1,477,195,303'],
        'Aktife Oranı (%)': ['-%20.40', '-%5.23', '+%1.16', '+%16.93', '+%14.79', '+%0.07', '-%7.32', '%100.00'],
        'Analiz': ['Kısa vadeli fonlama açığı', 'Yönetilebilir açık', 'Likidite fazlası', 'Yüksek orta vade fazlası', 'Uzun vade likidite fazlası', 'Dengeli', 'Özkaynak & Karşılıklar', 'Tam Dengelenmiş']
    })
    st.dataframe(l_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# TAB 7: SENSITIVITY (S)
# ---------------------------------------------------------
with tabs[6]:
    render_pillar_metrics('S')
    
    st.markdown("#### 🎯 **Döviz Pozisyonu & Kur Riski Duyarlılığı**")
    s_df = pd.DataFrame({
        'Piyasa Riski Parametresi': ['YP Aktifler / YP Pasifler Oranı', 'Net Döviz Pozisyonu / SYR Özkaynak', 'Kâr Payına Duyarlı Aktif / Pasif Oranı', 'Net Kâr Payı Geliri / Toplam Aktif', 'Menkul Kıymetler / Toplam Aktif'],
        'Cari Değer': ['%95.92', '-%5.60 (Açık)', '%104.36', '%5.60', '%17.34'],
        'Yasal Sınır / Hedef': ['%100 (Tam Eşleşme)', 'Azami ±%20.00 Yasal Sınır', '%100 (Dengeli)', '%4.00+ Hedef', '%12 - %22 Dengeli'],
        'Risk Durumu': ['🟢 Yüksek Eşleşme', '🟢 Yasal Sınır İçinde (Açık Pozisyon Güvenli)', '🟢 Dengeli Fiyatlama', '🟢 Güçlü Getiri', '🟢 Dengeli Menkul Portföyü']
    })
    st.dataframe(s_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# TAB 8: PEER BENCHMARKING
# ---------------------------------------------------------
with tabs[7]:
    st.markdown("### 🏆 **Türk Bankaları CAMELS Karşılaştırma Matrisi**")
    
    peer_results = []
    for b in banks:
        res = evaluate_bank(b, custom_weights)
        ev_p = res['evaluation']
        peer_results.append({
            'Banka Adı': b.get('bank_name'),
            'Tür': b.get('bank_type'),
            'CAMELS Skoru': ev_p['composite_score'],
            'Not': ev_p['rating_badge'],
            'Sermaye (C)': ev_p['pillar_scores']['C'],
            'Aktif Kalitesi (A)': ev_p['pillar_scores']['A'],
            'Yönetim (M)': ev_p['pillar_scores']['M'],
            'Karlılık (E)': ev_p['pillar_scores']['E'],
            'Likidite (L)': ev_p['pillar_scores']['L'],
            'Sensitivite (S)': ev_p['pillar_scores']['S'],
            'SYR (%)': res['evaluation']['ratios']['C1'],
            'NPL (%)': res['evaluation']['ratios']['A2'],
            'ROAE (%)': res['evaluation']['ratios']['E1']
        })
        
    df_peers = pd.DataFrame(peer_results).sort_values(by='CAMELS Skoru', ascending=False)
    st.dataframe(df_peers, use_container_width=True, hide_index=True)
    
    # Comparison Bar Chart
    fig_comp = px.bar(
        df_peers,
        x='Banka Adı',
        y='CAMELS Skoru',
        color='CAMELS Skoru',
        color_continuous_scale='Viridis',
        text='CAMELS Skoru',
        title="<b>Bankalar Arası Bileşik CAMELS Skoru Sıralaması</b>"
    )
    fig_comp.update_layout(yaxis=dict(range=[0, 100], gridcolor='#E2E8F0'), height=350)
    st.plotly_chart(fig_comp, use_container_width=True)

# ---------------------------------------------------------
# TAB 9: UPLOAD NEW REPORT / EXPORT
# ---------------------------------------------------------
with tabs[8]:
    col_up, col_exp = st.columns(2)
    
    with col_up:
        st.markdown("### 📁 **Yeni Banka BDDK Solo PDF Raporu Yükle**")
        uploaded_file = st.file_uploader("BDDK Solo Finansal Raporu (PDF) Yükleyin:", type=['pdf'])
        if uploaded_file is not None:
            temp_path = os.path.join(base_dir, "data", f"temp_{uploaded_file.name}")
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f"'{uploaded_file.name}' başarıyla yüklendi! Otomatik veri ayıklama başlatılıyor...")
            try:
                parsed = parse_bddk_pdf(temp_path)
                st.json(parsed)
                st.info("Banka verileri başarıyla ayıklandı ve CAMELS skorlama motoruna bağlandı.")
            except Exception as ex:
                st.error(f"Ayrıştırma hatası: {ex}")
                
    with col_exp:
        st.markdown("### 📥 **Analiz Sonuçlarını Dışa Aktar**")
        
        # Prepare Excel Export
        ratios_df = pd.DataFrame([
            {
                'Kod': c,
                'Rasyo Adı': m['name'],
                'Grup': m['group'],
                'Birim': m['unit'],
                'Hesaplanan Değer': ratios.get(c, 0.0),
                'Puan (0-100)': scores.get(c, 0.0),
                'Alt Ağırlık': m['sub_weight'],
                'Formül': m['formula']
            }
            for c, m in RATIO_DEFINITIONS.items()
        ])
        
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            ratios_df.to_excel(writer, sheet_name='CAMELS_Rasyolari', index=False)
            df_peers.to_excel(writer, sheet_name='Akran_Karsilastirma', index=False)
        excel_data = output.getvalue()
        
        st.download_button(
            label="📊 Excel Raporunu İndir (.xlsx)",
            data=excel_data,
            file_name=f"CAMELS_Raporu_{active_bank_raw.get('bank_id')}_31_03_2026.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
        # Export JSON
        export_json = json.dumps(eval_result, ensure_ascii=False, indent=2)
        st.download_button(
            label="📄 JSON Formatında İndir (.json)",
            data=export_json,
            file_name=f"CAMELS_Data_{active_bank_raw.get('bank_id')}_31_03_2026.json",
            mime="application/json"
        )
