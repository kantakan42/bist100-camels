# -*- coding: utf-8 -*-
import os, json
from src.camel_engine import calculate_ratios, compute_camel_scores

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

def get_all_banks():
    banks = []
    
    # 1. Kuveyt Türk (Verified Solo BDDK Report)
    kt_path = os.path.join(DATA_DIR, "kuveytturk_31_03_2026.json")
    if os.path.exists(kt_path):
        with open(kt_path, "r", encoding="utf-8") as f:
            banks.append(json.load(f))
            
    # 2. Albaraka Türk (Verified Solo BDDK Report)
    ab_path = os.path.join(DATA_DIR, "albarakaturk_31_03_2026.json")
    if os.path.exists(ab_path):
        with open(ab_path, "r", encoding="utf-8") as f:
            banks.append(json.load(f))
            
    # 3. Peer Sample Banks (Garanti BBVA, Akbank)
    sample_path = os.path.join(DATA_DIR, "sample_banks.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r", encoding="utf-8") as f:
            peers = json.load(f)
            banks.extend(peers)
            
    return banks

def get_bank_by_id(bank_id):
    banks = get_all_banks()
    for b in banks:
        if b.get("bank_id") == bank_id:
            return b
    return banks[0] if banks else None

def evaluate_bank(bank_raw_data, custom_weights=None):
    ratios = calculate_ratios(bank_raw_data)
    score_result = compute_camel_scores(ratios, custom_weights)
    return {
        "bank_info": {
            "bank_id": bank_raw_data.get("bank_id"),
            "bank_name": bank_raw_data.get("bank_name"),
            "bank_type": bank_raw_data.get("bank_type", "Katılım Bankası"),
            "report_period": bank_raw_data.get("report_period", "31.03.2026"),
            "branch_count": bank_raw_data.get("branch_count", 226),
            "employee_count": bank_raw_data.get("employee_count", 2787),
            "total_assets": bank_raw_data.get("total_assets", 0.0),
            "total_equity": bank_raw_data.get("total_equity", 0.0),
            "net_profit": bank_raw_data.get("net_profit", 0.0)
        },
        "raw_data": bank_raw_data,
        "evaluation": score_result
    }
