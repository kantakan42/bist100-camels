# -*- coding: utf-8 -*-
"""
CAMELS Rating Calculation & Scoring Engine
"""
from config import DEFAULT_GROUP_WEIGHTS, RATIO_DEFINITIONS, CAMEL_RATING_SCALE

def calculate_ratios(raw_data):
    """
    Computes all 37 ratios from extracted BDDK financial statement parameters.
    """
    total_assets = float(raw_data.get('total_assets', 1.0))
    total_equity = float(raw_data.get('total_equity', 1.0))
    total_liabilities = float(raw_data.get('total_liabilities', 1.0))
    
    net_profit = float(raw_data.get('net_profit', 0.0))
    ann_profit = float(raw_data.get('annualized_net_profit', net_profit * 4))
    
    ps_income = float(raw_data.get('profit_share_income', 0.0))
    ann_ps_income = float(raw_data.get('annualized_profit_share_income', ps_income * 4))
    
    ps_expense = float(raw_data.get('profit_share_expense', 0.0))
    ann_ps_expense = float(raw_data.get('annualized_profit_share_expense', ps_expense * 4))
    
    net_ps_income = float(raw_data.get('net_profit_share_income', ps_income - ps_expense))
    ann_net_ps_income = float(raw_data.get('annualized_net_ps_income', net_ps_income * 4))
    
    total_income = float(raw_data.get('total_income', 1.0))
    non_ps_income = float(raw_data.get('non_profit_share_income', 0.0))
    non_ps_expense = float(raw_data.get('non_profit_share_expense', 1.0))
    
    opex = float(raw_data.get('operating_expense', 1.0))
    ann_opex = float(raw_data.get('annualized_operating_expense', opex * 4))
    admin_personnel = float(raw_data.get('admin_personnel_expense', opex))
    provisions = float(raw_data.get('total_provisions_expense', 0.0))
    
    total_cash_loans = float(raw_data.get('total_cash_loans', 1.0))
    gross_npl = float(raw_data.get('gross_npl', 0.0))
    specific_provisions = float(raw_data.get('specific_provisions', 0.0))
    write_offs = float(raw_data.get('write_offs', 0.0))
    net_npl = max(0.0, gross_npl - specific_provisions)
    stage2_loans = float(raw_data.get('stage2_loans', 0.0))
    group_loans = float(raw_data.get('group_loans', 0.0))
    
    earning_assets = float(raw_data.get('earning_assets', total_assets * 0.9))
    cost_bearing_liabilities = float(raw_data.get('cost_bearing_liabilities', total_liabilities * 0.9))
    securities = float(raw_data.get('securities_portfolio', 0.0))
    core_liquids = float(raw_data.get('core_liquid_assets', 0.0))
    total_deposits = float(raw_data.get('total_deposits', 1.0))
    demand_deposits = float(raw_data.get('demand_deposits', 1.0))
    non_cash_loans = float(raw_data.get('non_cash_loans', 0.0))
    
    branch_count = max(1, int(raw_data.get('branch_count', 452)))
    emp_count = max(1, int(raw_data.get('employee_count', 6450)))
    
    # Regulatory items
    syr_car = float(raw_data.get('syr_car', 17.28))
    tier1_ratio = float(raw_data.get('tier1_ratio', 14.76))
    cet1_ratio = float(raw_data.get('cet1_ratio', 14.76))
    leverage_ratio = float(raw_data.get('leverage_ratio', 6.10))
    rwa = float(raw_data.get('rwa', 855996947.0))
    tier1_cap = float(raw_data.get('tier1_capital', 126343511.0))
    cet1_cap = float(raw_data.get('cet1_capital', 126343511.0))
    syr_equity = float(raw_data.get('syr_equity', 147938136.0))
    
    # Sensitivity items
    fx_assets = float(raw_data.get('fx_assets', 1.0))
    fx_liabilities = float(raw_data.get('fx_liabilities', 1.0))
    net_fx_position = float(raw_data.get('net_fx_position', 0.0))
    rate_sensitive_assets = float(raw_data.get('rate_sensitive_assets', earning_assets))
    rate_sensitive_liabilities = float(raw_data.get('rate_sensitive_liabilities', cost_bearing_liabilities))
    
    # Maturity gap items
    gap_demand = float(raw_data.get('liquidity_gap_demand', 0.0))
    gap_1m = float(raw_data.get('liquidity_gap_1m', 0.0))
    gap_1_3m = float(raw_data.get('liquidity_gap_1_3m', 0.0))
    gap_3_12m = float(raw_data.get('liquidity_gap_3_12m', 0.0))
    gap_1_5y = float(raw_data.get('liquidity_gap_1_5y', 0.0))
    gap_5y_plus = float(raw_data.get('liquidity_gap_5y_plus', 0.0))
    gap_unallocated = float(raw_data.get('liquidity_gap_unallocated', 0.0))

    r = {}
    
    # CAPITAL (C)
    r['C1'] = round(syr_car, 2)
    r['C2'] = round(tier1_ratio, 2)
    r['C3'] = round(cet1_ratio, 2)
    r['C4'] = round(leverage_ratio, 2)
    
    # ASSET QUALITY (A)
    r['A1'] = round((specific_provisions / max(1.0, gross_npl)) * 100.0, 2)
    r['A2'] = round(((gross_npl + write_offs) / max(1.0, total_cash_loans)) * 100.0, 2)
    r['A3'] = round((earning_assets / total_assets) * 100.0, 2)
    r['A4'] = round((group_loans / max(1.0, total_cash_loans)) * 100.0, 2)
    r['A6'] = round((net_npl / max(1.0, tier1_cap)) * 100.0, 2)
    r['A7'] = round((stage2_loans / max(1.0, total_cash_loans)) * 100.0, 2)
    r['A8'] = round((stage2_loans / max(1.0, cet1_cap)) * 100.0, 2)
    
    # MANAGEMENT (M)
    r['M1'] = round(ann_profit / emp_count, 2) # Bin TL/kişi
    r['M2'] = round((total_assets + non_cash_loans) / emp_count, 2) # Bin TL/kişi
    r['M3'] = round((net_ps_income / max(1.0, non_ps_expense)) * 100.0, 2)
    r['M4'] = round((non_ps_expense / max(1.0, total_income)) * 100.0, 2)
    r['M5'] = round((total_assets + non_cash_loans) / branch_count, 2) # Bin TL/şube
    r['M6'] = round((ann_opex / total_assets) * 100.0, 2)
    
    # EARNINGS (E)
    r['E1'] = round((ann_profit / total_equity) * 100.0, 2) # ROAE
    r['E2'] = round((ann_profit / total_assets) * 100.0, 2) # ROAA
    r['E3'] = round((non_ps_income / max(1.0, non_ps_expense)) * 100.0, 2)
    r['E4'] = round((admin_personnel / max(1.0, total_income)) * 100.0, 2)
    r['E5'] = round((ann_ps_income / max(1.0, earning_assets)) * 100.0, 2) # Asset yield
    r['E6'] = round((ann_ps_expense / max(1.0, cost_bearing_liabilities)) * 100.0, 2) # Cost of funds
    r['E7'] = round((ann_profit / max(1.0, rwa)) * 100.0, 2) # Return on RWA
    r['E8'] = round((provisions / max(1.0, net_profit)) * 100.0, 2)
    r['E9'] = round((ps_expense / max(1.0, ps_income)) * 100.0, 2)
    
    # SENSITIVITY (S)
    r['S1'] = round((fx_assets / max(1.0, fx_liabilities)) * 100.0, 2)
    r['S2'] = round(((rate_sensitive_assets - rate_sensitive_liabilities) / max(1.0, earning_assets)) * 100.0, 2)
    r['S3'] = round((net_fx_position / max(1.0, syr_equity)) * 100.0, 2)
    r['S4'] = round((rate_sensitive_assets / max(1.0, rate_sensitive_liabilities)) * 100.0, 2)
    r['S5'] = round((ann_net_ps_income / total_assets) * 100.0, 2)
    r['S6'] = round((securities / total_assets) * 100.0, 2)
    
    # LIQUIDITY (L)
    r['L1'] = round((core_liquids / total_assets) * 100.0, 2)
    r['L2'] = round((total_cash_loans / max(1.0, total_deposits)) * 100.0, 2)
    r['L3'] = round((gap_demand / total_assets) * 100.0, 2)
    r['L4'] = round((gap_1m / total_assets) * 100.0, 2)
    r['L5'] = round((gap_1_3m / total_assets) * 100.0, 2)
    r['L6'] = round((gap_3_12m / total_assets) * 100.0, 2)
    r['L7'] = round((gap_1_5y / total_assets) * 100.0, 2)
    r['L8'] = round((gap_5y_plus / total_assets) * 100.0, 2)
    r['L9'] = round((gap_unallocated / total_assets) * 100.0, 2)
    r['L10'] = round((core_liquids / max(1.0, demand_deposits)) * 100.0, 2)
    r['L11'] = round((core_liquids / max(1.0, total_liabilities)) * 100.0, 2)
    
    return r

def score_single_ratio(code, value):
    """
    Normalizes a single ratio value into a 0 - 100 score based on regulatory / industry benchmark curves.
    """
    m = RATIO_DEFINITIONS.get(code)
    if not m:
        return 75.0
        
    b = m['benchmarks']
    better = m['better']
    
    if better == 'higher':
        ex = b.get('excellent', 100.0)
        gd = b.get('good', 75.0)
        fr = b.get('fair', 50.0)
        pr = b.get('poor', 25.0)
        
        if value >= ex:
            return min(100.0, 90.0 + 10.0 * min(1.0, (value - ex) / (ex * 0.2 + 1e-5)))
        elif value >= gd:
            return 75.0 + 15.0 * ((value - gd) / (ex - gd + 1e-5))
        elif value >= fr:
            return 60.0 + 15.0 * ((value - fr) / (gd - fr + 1e-5))
        elif value >= pr:
            return 40.0 + 20.0 * ((value - pr) / (fr - pr + 1e-5))
        else:
            return max(10.0, 40.0 * (value / (pr + 1e-5)))
            
    elif better == 'lower':
        ex = b.get('excellent', 0.0)
        gd = b.get('good', 2.0)
        fr = b.get('fair', 5.0)
        pr = b.get('poor', 10.0)
        
        if value <= ex:
            return 95.0
        elif value <= gd:
            return 95.0 - 15.0 * ((value - ex) / (gd - ex + 1e-5))
        elif value <= fr:
            return 80.0 - 20.0 * ((value - gd) / (fr - gd + 1e-5))
        elif value <= pr:
            return 60.0 - 25.0 * ((value - fr) / (pr - fr + 1e-5))
        else:
            return max(5.0, 35.0 - 15.0 * min(2.0, (value - pr) / (pr + 1e-5)))
            
    elif better == 'target_100':
        target = b.get('target', 100.0)
        diff = abs(value - target)
        if diff <= 2.0:
            return 98.0
        elif diff <= 5.0:
            return 90.0
        elif diff <= 10.0:
            return 75.0
        elif diff <= 20.0:
            return 55.0
        else:
            return max(15.0, 50.0 - (diff - 20.0) * 1.5)
            
    elif better == 'target_0':
        diff = abs(value)
        if diff <= 2.0:
            return 98.0
        elif diff <= 6.0:
            return 88.0
        elif diff <= 12.0:
            return 70.0
        elif diff <= 20.0:
            return 50.0
        else:
            return max(10.0, 40.0 - (diff - 20.0))
            
    elif better == 'target_balanced':
        min_opt = b.get('optimal_min', 65.0)
        max_opt = b.get('optimal_max', 85.0)
        if min_opt <= value <= max_opt:
            return 95.0
        elif value < min_opt:
            diff = min_opt - value
            return max(40.0, 95.0 - diff * 2.0)
        else:
            diff = value - max_opt
            return max(30.0, 95.0 - diff * 2.5)
            
    return 75.0

def compute_camel_scores(calculated_ratios, group_weights=None):
    """
    Computes weighted pillar scores and composite CAMELS score (0 - 100) and Rating (1 - 5).
    """
    weights = group_weights or DEFAULT_GROUP_WEIGHTS
    
    # 1. Score each ratio
    ratio_scores = {}
    for code, val in calculated_ratios.items():
        ratio_scores[code] = round(score_single_ratio(code, val), 2)
        
    # 2. Compute Pillar Scores
    pillar_scores = {}
    for group_key in ['C', 'A', 'M', 'E', 'L', 'S']:
        group_ratios = [c for c, m in RATIO_DEFINITIONS.items() if m['group'] == group_key]
        total_sub_weight = sum(RATIO_DEFINITIONS[c]['sub_weight'] for c in group_ratios)
        
        p_score = 0.0
        for c in group_ratios:
            w = RATIO_DEFINITIONS[c]['sub_weight'] / (total_sub_weight if total_sub_weight > 0 else 1.0)
            p_score += ratio_scores.get(c, 75.0) * w
            
        pillar_scores[group_key] = round(p_score, 2)
        
    # 3. Composite Score
    total_group_weight = sum(weights.values())
    composite = sum(pillar_scores[k] * (weights[k] / total_group_weight) for k in weights)
    composite = round(composite, 2)
    
    # 4. Rating Mapping (1 - 5)
    matched_rating = CAMEL_RATING_SCALE[-1]
    for r in CAMEL_RATING_SCALE:
        if composite >= r['min_score']:
            matched_rating = r
            break
            
    return {
        'ratios': calculated_ratios,
        'ratio_scores': ratio_scores,
        'pillar_scores': pillar_scores,
        'composite_score': composite,
        'rating': matched_rating['rating'],
        'rating_label': matched_rating['label_tr'],
        'rating_badge': matched_rating['badge'],
        'rating_color': matched_rating['color'],
        'rating_desc': matched_rating['desc']
    }
