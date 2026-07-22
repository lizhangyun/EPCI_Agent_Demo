"""
EPCI Agent - 阶段3 基线规划构建脚本

从原始 Excel 文件加载全部对象，构建结构化基线模型，输出 baseline_model.json
"""

import json
import sys
from datetime import datetime, date, time as dtime
from pathlib import Path

import openpyxl

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent))
from xlsx_utils import safe_float_days, read_sheet_with_header_row, load_schedule

BASE = Path(__file__).parent.parent / "OIL_GSKW_Public_EPCI_Demo_Pack_V1"


def serialize(obj):
    """递归转换 datetime/date/time 为可序列化值"""
    if isinstance(obj, (datetime, date)):
        return obj.strftime("%Y-%m-%d")
    if isinstance(obj, dtime):
        # time(0,0) -> 0, time(12,0) -> 0.5, etc.
        return obj.hour / 24.0 + obj.minute / 1440.0 + obj.second / 86400.0
    if isinstance(obj, list):
        return [serialize(x) for x in obj]
    if isinstance(obj, dict):
        return {k: serialize(v) for k, v in obj.items()}
    return obj


# ============================================================
# 1. 加载 150 活动 + 前置关系
# ============================================================

def load_activities():
    """加载 BASELINE_SCHEDULE Schedule sheet 的 150 活动"""
    file = str(BASE / "03_BASELINE/BASELINE_SCHEDULE_REV00.xlsx")
    activities = load_schedule(file)
    print(f"  [OK] Loaded {len(activities)} activities")
    
    # 统计关键路径
    critical = [a for a in activities if a.get("Critical_Flag") == "Yes"]
    print(f"  [OK] Critical activities: {len(critical)}")
    
    # 统计 Milestone 类型
    milestones = [a for a in activities if a.get("Activity_Type") and "milestone" in str(a["Activity_Type"]).lower()]
    print(f"  [OK] Milestone-type activities: {len(milestones)}")
    
    return activities


def load_activity_network():
    """加载 ACTIVITY_NETWORK.xlsx 的前置关系"""
    file = str(BASE / "03_BASELINE/ACTIVITY_NETWORK.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    
    network = {}
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        # Find header row
        headers = None
        header_row = 1
        for row_idx in range(1, 6):
            row_vals = [cell.value for cell in ws[row_idx]]
            if any("Activity_ID" in str(v) for v in row_vals if v):
                headers = row_vals
                header_row = row_idx
                break
        
        if not headers:
            continue
        
        print(f"  [OK] ACTIVITY_NETWORK sheet '{sheet_name}' headers (row {header_row}): {headers}")
        
        for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
            if all(v is None for v in row):
                continue
            record = dict(zip(headers, row))
            act_id = record.get("Activity_ID")
            if act_id:
                if act_id not in network:
                    network[act_id] = serialize(record)
                else:
                    network[act_id].update(serialize(record))
    
    print(f"  [OK] Loaded {len(network)} network entries")
    return network


# ============================================================
# 2. 里程碑映射
# ============================================================

def load_milestones():
    """加载 MILESTONE_REGISTER.xlsx"""
    file = str(BASE / "03_BASELINE/MILESTONE_REGISTER.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    ws = wb["Milestones"]
    
    # Row 4 has headers
    headers = [cell.value for cell in ws[4]]
    print(f"  [OK] MILESTONE_REGISTER headers: {headers}")
    
    milestones = []
    for row in ws.iter_rows(min_row=5, values_only=True):
        if all(v is None for v in row):
            continue
        record = dict(zip(headers, row))
        milestones.append(serialize(record))
    
    print(f"  [OK] Loaded {len(milestones)} milestones")
    return milestones


# ============================================================
# 3. 作业窗口
# ============================================================

def load_operation_windows():
    """加载 OPERATION_WINDOWS.xlsx"""
    file = str(BASE / "06_CONSTRAINTS/OPERATION_WINDOWS.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    
    all_windows = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        # Find header row
        headers = None
        header_row = 1
        for row_idx in range(1, 6):
            row_vals = [cell.value for cell in ws[row_idx]]
            if any("Window_ID" in str(v) for v in row_vals if v):
                headers = row_vals
                header_row = row_idx
                break
        
        if not headers:
            continue
        
        print(f"  [OK] OPERATION_WINDOWS sheet '{sheet_name}' headers (row {header_row}): {headers}")
        
        for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
            if all(v is None for v in row):
                continue
            record = dict(zip(headers, row))
            win_id = record.get("Window_ID")
            if win_id:
                all_windows.append(serialize(record))
    
    print(f"  [OK] Loaded {len(all_windows)} operation windows")
    return all_windows


# ============================================================
# 4. 约束
# ============================================================

def load_constraints():
    """加载 CONSTRAINTS_AND_RULES.xlsx"""
    file = str(BASE / "06_CONSTRAINTS/CONSTRAINTS_AND_RULES.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    
    all_constraints = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        headers = None
        header_row = 1
        for row_idx in range(1, 6):
            row_vals = [cell.value for cell in ws[row_idx]]
            if any("Constraint_ID" in str(v) for v in row_vals if v):
                headers = row_vals
                header_row = row_idx
                break
        
        if not headers:
            continue
        
        print(f"  [OK] CONSTRAINTS sheet '{sheet_name}' headers (row {header_row}): {headers}")
        
        for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
            if all(v is None for v in row):
                continue
            record = dict(zip(headers, row))
            if record.get("Constraint_ID"):
                all_constraints.append(serialize(record))
    
    print(f"  [OK] Loaded {len(all_constraints)} constraints")
    return all_constraints


# ============================================================
# 5. 物料
# ============================================================

def load_materials():
    """加载 MATERIAL_REGISTER.xlsx"""
    file = str(BASE / "04_PROCUREMENT/MATERIAL_REGISTER.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    
    all_materials = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        headers = None
        header_row = 1
        for row_idx in range(1, 6):
            row_vals = [cell.value for cell in ws[row_idx]]
            if any("Material_ID" in str(v) for v in row_vals if v):
                headers = row_vals
                header_row = row_idx
                break
        
        if not headers:
            continue
        
        print(f"  [OK] MATERIAL_REGISTER sheet '{sheet_name}' headers (row {header_row}): {headers}")
        
        for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
            if all(v is None for v in row):
                continue
            record = dict(zip(headers, row))
            if record.get("Material_ID"):
                all_materials.append(serialize(record))
    
    print(f"  [OK] Loaded {len(all_materials)} materials")
    return all_materials


# ============================================================
# 6. 船舶
# ============================================================

def load_vessels():
    """加载 VESSEL_REGISTER.xlsx"""
    file = str(BASE / "05_RESOURCES/VESSEL_REGISTER.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    
    all_vessels = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        headers = None
        header_row = 1
        for row_idx in range(1, 6):
            row_vals = [cell.value for cell in ws[row_idx]]
            if any("Resource_ID" in str(v) or "Vessel_ID" in str(v) for v in row_vals if v):
                headers = row_vals
                header_row = row_idx
                break
        
        if not headers:
            continue
        
        print(f"  [OK] VESSEL_REGISTER sheet '{sheet_name}' headers (row {header_row}): {headers}")
        
        for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
            if all(v is None for v in row):
                continue
            record = dict(zip(headers, row))
            rid = record.get("Resource_ID") or record.get("Vessel_ID")
            if rid:
                all_vessels.append(serialize(record))
    
    print(f"  [OK] Loaded {len(all_vessels)} vessels")
    return all_vessels


# ============================================================
# 7. 设施
# ============================================================

def load_facilities():
    """加载 FACILITY_REGISTER.xlsx"""
    file = str(BASE / "02_PROJECT_CONTEXT/FACILITY_REGISTER.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    
    all_facilities = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        headers = None
        header_row = 1
        for row_idx in range(1, 6):
            row_vals = [cell.value for cell in ws[row_idx]]
            if any("Facility_ID" in str(v) for v in row_vals if v):
                headers = row_vals
                header_row = row_idx
                break
        
        if not headers:
            continue
        
        print(f"  [OK] FACILITY_REGISTER sheet '{sheet_name}' headers (row {header_row}): {headers}")
        
        for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
            if all(v is None for v in row):
                continue
            record = dict(zip(headers, row))
            if record.get("Facility_ID"):
                all_facilities.append(serialize(record))
    
    print(f"  [OK] Loaded {len(all_facilities)} facilities")
    return all_facilities


# ============================================================
# 8. 当前进度
# ============================================================

def load_current_progress():
    """加载 CURRENT_PROGRESS_REV01.xlsx 的进度数据"""
    file = str(BASE / "07_PROGRESS/CURRENT_PROGRESS_REV01.xlsx")
    wb = openpyxl.load_workbook(file, data_only=True)
    
    float_cols = {"Finish_Variance_Days", "Duration_Days", "Lag_Days"}
    
    progress = {}
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        headers = None
        header_row = 1
        for row_idx in range(1, 6):
            row_vals = [cell.value for cell in ws[row_idx]]
            if any("Activity_ID" in str(v) for v in row_vals if v):
                headers = row_vals
                header_row = row_idx
                break
        
        if not headers:
            continue
        
        print(f"  [OK] CURRENT_PROGRESS sheet '{sheet_name}' headers (row {header_row}): {headers}")
        
        for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
            if all(v is None for v in row):
                continue
            record = {}
            for h, v in zip(headers, row):
                if h in float_cols:
                    record[h] = safe_float_days(v)
                elif isinstance(v, (datetime, date)):
                    record[h] = v.strftime("%Y-%m-%d")
                elif isinstance(v, dtime):
                    record[h] = safe_float_days(v)
                else:
                    record[h] = v
            act_id = record.get("Activity_ID")
            if act_id:
                if act_id not in progress:
                    progress[act_id] = {}
                progress[act_id].update(record)
    
    print(f"  [OK] Loaded progress for {len(progress)} activities")
    return progress


# ============================================================
# 9. 验证关键路径 + 延误传播链
# ============================================================

def verify_critical_path(activities):
    """验证关键路径链"""
    critical = [a for a in activities if a.get("Critical_Flag") == "Yes"]
    critical_ids = [a["Activity_ID"] for a in critical]
    
    print(f"  Critical activities ({len(critical_ids)}):")
    for a in critical:
        preds = a.get("Predecessors")
        print(f"    {a['Activity_ID']:8s} | {a['Activity_Name']:50s} | Pred={preds} | Float={a.get('Total_Float_Days')}")
    
    # 验证已知链
    expected_chain = ["DCE-017", "DCE-018", "DCE-019", "DCE-020", "MAR-010", "MAR-011", "MAR-012", "MAR-014", "COM-001", "COM-003", "COM-005", "COM-007", "COM-008"]
    
    missing = [x for x in expected_chain if x not in critical_ids]
    if missing:
        print(f"  [WARN] Missing from critical path: {missing}")
    else:
        print(f"  [OK] All 13 expected critical activities found in chain")
    
    # Check ON-018
    if "ON-018" in critical_ids:
        print(f"  [OK] ON-018 also critical (14th)")
    
    return critical


def verify_delay_chain(activities, progress):
    """验证延误传播链"""
    chain_ids = ["DCE-017", "DCE-018", "DCE-019", "DCE-020", "MAR-010", "MAR-012", "MAR-014", "COM-001", "COM-003", "COM-005", "COM-007", "COM-008"]
    
    print("  Delay propagation chain:")
    for act_id in chain_ids:
        base_act = next((a for a in activities if a["Activity_ID"] == act_id), None)
        prog_act = progress.get(act_id, {})
        
        baseline_finish = base_act.get("Finish") if base_act else "?"
        forecast_finish = prog_act.get("Forecast_Finish") or prog_act.get("EFC_Finish") or "?"
        status = prog_act.get("Status") or prog_act.get("Activity_Status") or "?"
        variance = prog_act.get("Variance_Days") or prog_act.get("Finish_Variance") or "?"
        
        print(f"    {act_id:8s} | Baseline={baseline_finish} | Forecast={forecast_finish} | Status={status} | Var={variance}")
    
    return chain_ids


# ============================================================
# 10. 构建基线模型
# ============================================================

def build_baseline_model(activities, network, milestones, windows, constraints, materials, vessels, facilities, progress, critical_path):
    """构建结构化基线模型"""
    
    # 构建活动索引
    activity_index = {}
    for a in activities:
        aid = a["Activity_ID"]
        # 合并进度数据
        if aid in progress:
            a["progress"] = progress[aid]
        activity_index[aid] = a
    
    # 里程碑映射
    milestone_map = {}
    for ms in milestones:
        ms_id = ms.get("Milestone_ID")
        act_id = ms.get("Activity_ID")
        milestone_map[ms_id] = {
            "milestone": ms,
            "activity": activity_index.get(act_id, {})
        }
    
    # 窗口关联活动映射
    window_activities = {}
    for w in windows:
        win_id = w.get("Window_ID")
        linked = w.get("Linked_Activities") or w.get("Activity_IDs") or w.get("Activities")
        window_activities[win_id] = w
    
    model = {
        "model_version": "BASELINE_MODEL_V1",
        "baseline_source": "BASELINE_SCHEDULE_REV00.xlsx",
        "baseline_approved": "2025-02-24 (PM-010)",
        "data_date": "2026-04-30",
        "project_id": "OIL-GSKW-DEMO-V1",
        "summary": {
            "total_activities": len(activities),
            "critical_activities": len(critical_path),
            "milestone_type_activities": len([a for a in activities if a.get("Activity_Type") and "milestone" in str(a["Activity_Type"]).lower()]),
            "milestones_registered": len(milestones),
            "operation_windows": len(windows),
            "constraints": len(constraints),
            "materials": len(materials),
            "vessels": len(vessels),
            "facilities": len(facilities),
        },
        "activities": activity_index,
        "milestones": milestone_map,
        "operation_windows": window_activities,
        "constraints": {c.get("Constraint_ID"): c for c in constraints if c.get("Constraint_ID")},
        "materials": {m.get("Material_ID"): m for m in materials if m.get("Material_ID")},
        "vessels": {v.get("Resource_ID") or v.get("Vessel_ID"): v for v in vessels if v.get("Resource_ID") or v.get("Vessel_ID")},
        "facilities": {f.get("Facility_ID"): f for f in facilities if f.get("Facility_ID")},
        "critical_path": [a["Activity_ID"] for a in critical_path],
        "delay_propagation_root": "MAT-DCE-WHCP",
    }
    
    return model


# ============================================================
# Main
# ============================================================

def main():
    print("=" * 60)
    print("EPCI Agent - Stage 3: Baseline Model Construction")
    print("=" * 60)
    
    print("\n[1/9] Loading activities...")
    activities = load_activities()
    
    print("\n[2/9] Loading activity network...")
    network = load_activity_network()
    
    print("\n[3/9] Loading milestones...")
    milestones = load_milestones()
    
    print("\n[4/9] Loading operation windows...")
    windows = load_operation_windows()
    
    print("\n[5/9] Loading constraints...")
    constraints = load_constraints()
    
    print("\n[6/9] Loading materials...")
    materials = load_materials()
    
    print("\n[7/9] Loading vessels...")
    vessels = load_vessels()
    
    print("\n[8/9] Loading facilities...")
    facilities = load_facilities()
    
    print("\n[9/9] Loading current progress...")
    progress = load_current_progress()
    
    print("\n" + "=" * 60)
    print("Verifying critical path...")
    print("=" * 60)
    critical = verify_critical_path(activities)
    
    print("\n" + "=" * 60)
    print("Verifying delay propagation chain...")
    print("=" * 60)
    chain = verify_delay_chain(activities, progress)
    
    print("\n" + "=" * 60)
    print("Building baseline model...")
    print("=" * 60)
    model = build_baseline_model(
        activities, network, milestones, windows,
        constraints, materials, vessels, facilities, progress,
        critical
    )
    
    output_path = Path(__file__).parent.parent / "baseline_model.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(serialize(model), f, ensure_ascii=False, indent=2)
    
    print(f"\n[OK] Baseline model written to {output_path}")
    print(f"     File size: {output_path.stat().st_size / 1024:.1f} KB")
    
    # Print summary
    print(f"\n{'=' * 60}")
    print("BASELINE MODEL SUMMARY")
    print(f"{'=' * 60}")
    for k, v in model["summary"].items():
        print(f"  {k}: {v}")
    print(f"\n  Critical path: {' -> '.join(model['critical_path'])}")
    print(f"  Delay root: {model['delay_propagation_root']}")


if __name__ == "__main__":
    main()
