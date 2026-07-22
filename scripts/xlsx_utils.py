"""
EPCI Agent - Excel 数据读取工具

解决 openpyxl 读取 Excel 时的常见问题：
1. Total_Float_Days 被读成 datetime（如 datetime(1900,1,10) = 10 天）
2. 表头不在第 1 行（某些 sheet 有标题行 + 说明行 + 空行 + 表头）
3. 日期格式统一为 ISO 字符串

用法：
    from scripts.xlsx_utils import load_schedule, safe_float_days, read_sheet_with_header_row

    # 方式1：直接用 wrapper 函数读取 Schedule
    activities = load_schedule("path/to/BASELINE_SCHEDULE_REV00.xlsx")
    for a in activities:
        print(a["Activity_ID"], a["Total_Float_Days"])  # 已转换为 int

    # 方式2：单独调用转换函数
    from datetime import datetime, timedelta
    val = safe_float_days(datetime(1900, 1, 10))  # -> 10

    # 方式3：读取任意 sheet（自动找表头行）
    rows = read_sheet_with_header_row("path/to/file.xlsx", "SheetName")
"""

from datetime import datetime, date, time, timedelta
from typing import Any

import openpyxl


# ---------------------------------------------------------------------------
# 1. Float 天数转换
# ---------------------------------------------------------------------------

def safe_float_days(value: Any) -> int | float | None:
    """
    将 openpyxl 读取的 Total_Float_Days 值统一转换为天数（int/float）。

    - datetime -> 基于 Excel 纪元 1900-01-00（即 1900-01-01 前一天）计算天数差
      例: datetime(1900, 1, 10) -> 10
    - time -> 视为 Excel 序列号的小时/分钟部分（time(0,0)=0, time(12,0)=0.5）
    - int/float -> 直接返回
    - None / 空值 -> None
    - str -> 尝试 float()，失败返回 None
    """
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, datetime):
        excel_epoch = datetime(1900, 1, 1)
        delta = value - excel_epoch
        return delta.days + 1  # +1 因为 1900-01-01 = serial 1
    if isinstance(value, date):
        excel_epoch = datetime(1900, 1, 1)
        delta = datetime(value.year, value.month, value.day) - excel_epoch
        return delta.days + 1
    if isinstance(value, time):
        # time(0,0) = 0 天（关键路径 Float=0 的情况）
        # time(12,0) = 0.5 天（半天）
        return value.hour / 24.0 + value.minute / 1440.0 + value.second / 86400.0
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


# ---------------------------------------------------------------------------
# 2. 自动定位表头行
# ---------------------------------------------------------------------------

def _find_header_row(ws, max_scan: int = 10) -> int:
    """
    在前 max_scan 行中找到真正的表头行（包含 'Activity_ID' 或第一列非空且非合并标题的行）。
    返回行号（1-based）。
    """
    common_headers = {"Activity_ID", "Milestone_ID", "WBS", "Material_ID",
                      "Resource_ID", "Constraint_ID", "Window_ID", "Facility_ID"}
    for row_idx in range(1, min(max_scan + 1, ws.max_row + 1)):
        row_values = [cell.value for cell in ws[row_idx]]
        if any(v in common_headers for v in row_values if v is not None):
            return row_idx
    return 1  # fallback


def read_sheet_with_header_row(
    file_path: str,
    sheet_name: str,
    header_row: int | None = None,
    float_columns: list[str] | None = None,
) -> list[dict[str, Any]]:
    """
    读取 Excel sheet，自动定位表头行，返回 dict 列表。

    - header_row: 手动指定表头行（1-based）；None 则自动探测
    - float_columns: 需要做 safe_float_days 转换的列名列表
    """
    wb = openpyxl.load_workbook(file_path, data_only=True)
    ws = wb[sheet_name]

    if header_row is None:
        header_row = _find_header_row(ws)

    headers = [cell.value for cell in ws[header_row]]
    # 去掉 None 表头
    cleaned_headers = [h if h else f"col_{i}" for i, h in enumerate(headers)]

    float_cols_set = set(float_columns) if float_columns else set()

    result = []
    for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
        if all(v is None for v in row):
            continue
        record = {}
        for i, (h, v) in enumerate(zip(cleaned_headers, row)):
            if h in float_cols_set:
                record[h] = safe_float_days(v)
            elif isinstance(v, datetime):
                record[h] = v.strftime("%Y-%m-%d")
            else:
                record[h] = v
        result.append(record)

    wb.close()
    return result


# ---------------------------------------------------------------------------
# 3. Schedule 专用快捷加载
# ---------------------------------------------------------------------------

FLOAT_COLS = ["Total_Float_Days", "Lag_Days", "Duration_Days", "Buffer_Days"]


def load_schedule(file_path: str) -> list[dict[str, Any]]:
    """
    读取 BASELINE_SCHEDULE 或 CURRENT_PROGRESS 的 Schedule sheet，
    自动处理表头行和 Float 转换。

    返回 list[dict]，每个 dict 是一行活动。
    """
    return read_sheet_with_header_row(
        file_path,
        sheet_name="Schedule",
        float_columns=FLOAT_COLS,
    )


# ---------------------------------------------------------------------------
# 4. 自测
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # 测试 safe_float_days
    assert safe_float_days(datetime(1900, 1, 10)) == 10, "datetime(1900,1,10) should be 10"
    assert safe_float_days(time(0, 0)) == 0, "time(0,0) should be 0"
    assert safe_float_days(15) == 15, "int 15 should be 15"
    assert safe_float_days(0) == 0, "int 0 should be 0"
    assert safe_float_days(None) is None, "None should be None"
    assert safe_float_days("7") == 7.0, "str '7' should be 7.0"
    print("[OK] safe_float_days tests passed")

    # 测试读取 BASELINE_SCHEDULE
    import os
    base = "OIL_GSKW_Public_EPCI_Demo_Pack_V1/03_BASELINE/BASELINE_SCHEDULE_REV00.xlsx"
    if os.path.exists(base):
        activities = load_schedule(base)
        print(f"[OK] Loaded {len(activities)} activities from BASELINE_SCHEDULE")
        # 验证 Float 值已正确转换
        criticals = [a for a in activities if a.get("Critical_Flag") == "Yes"]
        print(f"     Critical activities: {len(criticals)}")
        for c in criticals[:3]:
            print(f"     {c['Activity_ID']} | Float={c['Total_Float_Days']} | Type={type(c['Total_Float_Days']).__name__}")
    else:
        print("[SKIP] BASELINE_SCHEDULE not found, skipping integration test")
