# -*- coding: utf-8 -*-
"""
Interactive Plotly Visualizations for CAMELS Rating Dashboard
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from config import GROUP_NAMES, CAMEL_RATING_SCALE, RATIO_DEFINITIONS

def create_radar_chart(pillar_scores, bank_name="Kuveyt Türk", peer_avg=None):
    categories = [
        'C: Sermaye\n(Capital)',
        'A: Aktif Kalitesi\n(Asset Quality)',
        'M: Yönetim\n(Management)',
        'E: Karlılık\n(Earnings)',
        'L: Likidite\n(Liquidity)',
        'S: Sensitivite\n(Sensitivity)'
    ]
    keys = ['C', 'A', 'M', 'E', 'L', 'S']
    values = [pillar_scores.get(k, 75.0) for k in keys]
    values.append(values[0])
    cats = categories + [categories[0]]
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=cats,
        fill='toself',
        fillcolor='rgba(16, 185, 129, 0.25)',
        line=dict(color='#10B981', width=3),
        name=bank_name,
        marker=dict(size=8, color='#10B981')
    ))
    
    if peer_avg:
        p_vals = [peer_avg.get(k, 70.0) for k in keys]
        p_vals.append(p_vals[0])
        fig.add_trace(go.Scatterpolar(
            r=p_vals,
            theta=cats,
            fill='toself',
            fillcolor='rgba(59, 130, 246, 0.12)',
            line=dict(color='#3B82F6', width=2, dash='dash'),
            name='Sektör Ortalaması (Peer Avg)',
            marker=dict(size=6, color='#3B82F6')
        ))
        
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=10, color='#64748B'),
                gridcolor='#E2E8F0',
                linecolor='#CBD5E1'
            ),
            angularaxis=dict(
                tickfont=dict(size=12, color='#1E293B'),
                gridcolor='#E2E8F0',
                linecolor='#CBD5E1'
            ),
            bgcolor='rgba(248, 250, 252, 0.5)'
        ),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        margin=dict(l=40, r=40, t=30, b=40),
        height=380,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

def create_gauge_chart(score, rating, rating_label, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"<b>CAMELS Notu: {rating_label}</b>", 'font': {'size': 18, 'color': '#0F172A'}},
        number={'suffix': " / 100", 'font': {'size': 32, 'color': color}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#94A3B8", 'tickvals': [0, 35, 50, 65, 80, 100]},
            'bar': {'color': color, 'thickness': 0.3},
            'bgcolor': "#F1F5F9",
            'borderwidth': 1,
            'bordercolor': "#CBD5E1",
            'steps': [
                {'range': [0, 35], 'color': 'rgba(239, 68, 68, 0.25)'},
                {'range': [35, 50], 'color': 'rgba(249, 115, 22, 0.25)'},
                {'range': [50, 65], 'color': 'rgba(245, 158, 11, 0.25)'},
                {'range': [65, 80], 'color': 'rgba(59, 130, 246, 0.25)'},
                {'range': [80, 100], 'color': 'rgba(16, 185, 129, 0.25)'}
            ],
            'threshold': {
                'line': {'color': "#0F172A", 'width': 4},
                'thickness': 0.8,
                'value': score
            }
        }
    ))
    fig.update_layout(
        height=260,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)'
    )
    return fig

def create_pillar_bar_chart(pillar_scores, group_weights):
    keys = ['C', 'A', 'M', 'E', 'L', 'S']
    names = [GROUP_NAMES[k]['tr'] for k in keys]
    scores = [pillar_scores.get(k, 0) for k in keys]
    weights = [group_weights.get(k, 0) * 100 for k in keys]
    
    colors = []
    for s in scores:
        if s >= 80: colors.append('#10B981')
        elif s >= 65: colors.append('#3B82F6')
        elif s >= 50: colors.append('#F59E0B')
        elif s >= 35: colors.append('#F97316')
        else: colors.append('#EF4444')
        
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=['C: Sermaye', 'A: Aktif Kalitesi', 'M: Yönetim', 'E: Karlılık', 'L: Likidite', 'S: Sensitivite'],
        y=scores,
        text=[f"<b>{s:.1f}</b><br>(Ağırlık: %{w:.0f})" for s, w in zip(scores, weights)],
        textposition='outside',
        marker=dict(color=colors, line=dict(color='#0F172A', width=1)),
        hovertemplate="<b>%{x}</b><br>Skor: %{y:.1f}/100<extra></extra>"
    ))
    
    fig.update_layout(
        yaxis=dict(range=[0, 115], title="Puan (0 - 100)", gridcolor='#E2E8F0'),
        xaxis=dict(title="CAMELS Boyutları", tickfont=dict(size=12)),
        height=320,
        margin=dict(l=30, r=30, t=20, b=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

def create_liquidity_gap_chart(raw_data):
    buckets = [
        'Vadesiz\n(Demand)',
        '1 Aya Kadar\n(<= 1M)',
        '1 - 3 Ay\n(1-3M)',
        '3 - 12 Ay\n(3-12M)',
        '1 - 5 Yıl\n(1-5Y)',
        '5 Yıl Üzeri\n(> 5Y)',
        'Dağıtılamayan\n(Unalloc)'
    ]
    gaps = [
        raw_data.get('liquidity_gap_demand', -301284406.0) / 1000.0,
        raw_data.get('liquidity_gap_1m', -77250070.0) / 1000.0,
        raw_data.get('liquidity_gap_1_3m', 17140462.0) / 1000.0,
        raw_data.get('liquidity_gap_3_12m', 250051401.0) / 1000.0,
        raw_data.get('liquidity_gap_1_5y', 218450876.0) / 1000.0,
        raw_data.get('liquidity_gap_5y_plus', 1027551.0) / 1000.0,
        raw_data.get('liquidity_gap_unallocated', -108135814.0) / 1000.0
    ]
    
    colors = ['#EF4444' if g < 0 else '#10B981' for g in gaps]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=buckets,
        y=gaps,
        marker=dict(color=colors),
        text=[f"{g:+,.1f} Milyon TL" for g in gaps],
        textposition='outside',
        hovertemplate="<b>%{x}</b><br>Likidite Açığı/Fazlası: %{y:,.1f} Milyon TL<extra></extra>"
    ))
    
    cum_gaps = []
    c = 0.0
    for g in gaps[:-1]:
        c += g
        cum_gaps.append(c)
    cum_gaps.append(c + gaps[-1])
    
    fig.add_trace(go.Scatter(
        x=buckets,
        y=cum_gaps,
        mode='lines+markers',
        name='Kümülatif Açık/Fazla',
        line=dict(color='#3B82F6', width=3),
        marker=dict(size=8, color='#1D4ED8')
    ))
    
    fig.update_layout(
        title="<b>Vade Dilimlerine Göre Likidite Açığı / Fazlası (Milyon TL)</b>",
        yaxis=dict(title="Milyon TL", gridcolor='#E2E8F0', zerolinecolor='#64748B', zerolinewidth=2),
        xaxis=dict(tickfont=dict(size=11)),
        height=380,
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

def create_loan_stages_donut(raw_data):
    st1 = raw_data.get('stage1_loans', 570104893.0) / 1000.0
    st2 = raw_data.get('stage2_loans', 52840808.0) / 1000.0
    st3 = raw_data.get('stage3_loans', 19742552.0) / 1000.0
    
    labels = ['Aşama 1 (Standart Krediler)', 'Aşama 2 (Yakın İzleme)', 'Aşama 3 (Donuk / NPL)']
    values = [st1, st2, st3]
    colors = ['#10B981', '#F59E0B', '#EF4444']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.55,
        marker=dict(colors=colors, line=dict(color='#FFFFFF', width=2)),
        textinfo='label+percent',
        hoverinfo='label+value+percent'
    )])
    
    fig.update_layout(
        title="<b>Kredi Portföyü Aşama Dağılımı (Milyon TL)</b>",
        height=320,
        margin=dict(l=20, r=20, t=40, b=20),
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)'
    )
    return fig
