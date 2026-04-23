"""
BOM 导入服务
支持 Excel(xlsx/xls) 和 CSV 文件的智能表头映射导入
"""
import io
import csv
import logging
from typing import Optional
from decimal import Decimal

import pandas as pd
from sqlalchemy.orm import Session

from app.models.bom import ProductBom, ProductBomItem
from app.services.bom_service import BomService

logger = logging.getLogger(__name__)

# ----------------------------------------------------------
# 表头智能映射配置
# ----------------------------------------------------------

# BOM 表头字段 → 别名列表（不区分大小写/全角半角）
BOM_HEADER_ALIASES = {
    "bom_code":    ["bom编码", "编码", "bom编号", "bomcode", "code", "bom_code", "bomno", "bom_no", "编号"],
    "product_model": ["产品型号", "型号", "product_model", "model", "产品", "productmodel"],
    "device_type":  ["设备类型", "类型", "device_type", "type", "设备"],
    "version":      ["版本", "ver", "version", "v"],
    "remark":       ["备注", "remark", "memo", "说明", "description"],
}

# 物料明细表头字段 → 别名列表
ITEM_HEADER_ALIASES = {
    "part_code":      ["物料编码", "部件编码", "编码", "part_code", "partcode", "code", "part_code", "件号", "件号编码"],
    "part_name":      ["物料名称", "部件名称", "名称", "part_name", "partname", "name", "部件名", "物料"],
    "spec":           ["规格", "spec", "规格型号", "型号规格", "规格说明", "description"],
    "quantity":       ["用量", "数量", "quantity", "qty", "count", "num", "需用量"],
    "unit":           ["单位", "unit", "pcs", "个", "套", "件", "米", "kg"],
    "level":          ["层级", "level", "层", "bom层级", "l"],
    "parent_item_id": ["父项序号", "parent", "父项", "parent_id", "上级", "父级"],
    "is_optional":    ["是否必选", "optional", "必选", "可选", "is_optional", "must"],
    "remark":         ["备注", "remark", "memo", "说明"],
}


def _normalize(s: str) -> str:
    """将字符串归一化：去除空格、转为小写"""
    if not s:
        return ""
    s = str(s).strip().lower()
    return s


def _match_header(raw_headers: list[str], alias_map: dict[str, list[str]]) -> dict[str, int]:
    """
    根据别名表，自动匹配文件表头列 -> 目标字段名，返回 {目标字段名: 列索引}。

    匹配逻辑：逐列遍历，找别名表中任意别名能匹配的字段。
    未匹配的列返回 -1。
    """
    result = {}
    matched_cols = set()

    # 优先精确匹配（归一化后相等）
    norm_to_col: dict[str, int] = {}
    for idx, h in enumerate(raw_headers):
        norm = _normalize(h)
        if norm:
            norm_to_col[norm] = idx

    for field, aliases in alias_map.items():
        for alias in aliases:
            norm_alias = _normalize(alias)
            if norm_alias in norm_to_col:
                col_idx = norm_to_col[norm_alias]
                if col_idx not in matched_cols:
                    result[field] = col_idx
                    matched_cols.add(col_idx)
                    break

    return result


def _parse_file(file_bytes: bytes, filename: str) -> pd.DataFrame:
    """根据文件名后缀解析文件，返回 DataFrame（第一行作为 header）"""
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""

    if ext in ("xlsx", "xls"):
        # Excel 文件：读取第一个 sheet，全部数据（含 header）
        try:
            df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=0, header=0, dtype=str)
        except Exception:
            # 尝试其他引擎
            df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=0, header=0, dtype=str, engine="openpyxl")
    elif ext == "csv":
        # CSV：依次尝试 UTF-8 / GBK 编码
        for enc in ("utf-8", "gbk", "gb2312"):
            try:
                df = pd.read_csv(io.BytesIO(file_bytes), encoding=enc, dtype=str)
                break
            except UnicodeDecodeError:
                continue
        else:
            raise ValueError("CSV 文件编码不支持，请保存为 UTF-8 或 GBK 格式")
    else:
        raise ValueError(f"不支持的文件格式：.{ext}，仅支持 xlsx / xls / csv")

    # 清理空列和全空行
    df = df.dropna(how="all").reset_index(drop=True)
    return df


def parse_import_preview(file_bytes: bytes, filename: str) -> dict:
    """
    步骤1：预览文件，自动解析表头映射，返回列信息和预览数据。
    """
    df = _parse_file(file_bytes, filename)

    # 智能映射 BOM 表头和物料表头
    bom_mapping = _match_header(list(df.columns), BOM_HEADER_ALIASES)
    item_mapping = _match_header(list(df.columns), ITEM_HEADER_ALIASES)

    # 读取前 5 行作为预览数据
    preview_rows = df.head(5).fillna("").values.tolist()
    col_names = list(df.columns)

    # 统计有效行数（至少包含 part_code 或 part_name 的行视为物料行）
    valid_rows = 0
    code_col = item_mapping.get("part_code", -1)
    name_col = item_mapping.get("part_name", -1)
    for _, row in df.iterrows():
        code = str(row.iloc[code_col]).strip() if code_col >= 0 else ""
        name = str(row.iloc[name_col]).strip() if name_col >= 0 else ""
        if code or name:
            valid_rows += 1

    return {
        "columns": col_names,
        "bom_mapping": bom_mapping,
        "item_mapping": item_mapping,
        "total_rows": int(len(df)),
        "valid_rows": valid_rows,
        "preview": preview_rows,
    }


def do_import(file_bytes: bytes, filename: str, bom_header: dict, item_mapping: dict,
              user_id: int, db: Session) -> dict:
    """
    步骤2：根据确认的映射关系，执行导入。

    bom_header: {"bom_code": ..., "product_model": ..., "device_type": ..., "version": ..., "remark": ...}
    item_mapping: {"part_code": 列索引, "part_name": 列索引, ...}
    """
    df = _parse_file(file_bytes, filename)

    # ---- 提取 BOM 表头数据 ----
    bom_code = _get_cell(df, bom_header, "bom_code", 0, "")
    product_model = _get_cell(df, bom_header, "product_model", 0, "") or ""
    device_type = _get_cell(df, bom_header, "device_type", 0, "") or ""
    version = _get_cell(df, bom_header, "version", 0, "") or "V1.0"
    remark = _get_cell(df, bom_header, "remark", 0, "") or ""

    if not device_type:
        raise ValueError("设备类型（device_type）不能为空")

    # 提取物料明细
    items = []
    for i in range(len(df)):
        row = df.iloc[i]
        part_code = _get_cell(df, item_mapping, "part_code", i, "")
        part_name = _get_cell(df, item_mapping, "part_name", i, "")
        if not part_code and not part_name:
            continue

        items.append({
            "part_code": part_code or f"AUTO-{i+1:04d}",
            "part_name": part_name or part_code or "未知物料",
            "spec": _get_cell(df, item_mapping, "spec", i, ""),
            "quantity": _get_float(item_mapping, df, "quantity", i, 1.0),
            "unit": _get_cell(df, item_mapping, "unit", i, "PCS"),
            "level": _get_int(item_mapping, df, "level", i, 1),
            "parent_item_id": None,
            "is_optional": _get_int(item_mapping, df, "is_optional", i, 0),
            "remark": _get_cell(df, item_mapping, "remark", i, ""),
        })

    if not items:
        raise ValueError("未找到有效的物料数据")

    # ---- 调用BomService.create ----
    bom_data = {
        "product_model": product_model,
        "device_type": device_type,
        "version": version,
        "remark": remark,
        "items": items,
    }

    bom = BomService.create(db, bom_data, user_id)
    logger.info("BOM导入成功: bom_id=%d, bom_code=%s, items=%d", bom.id, bom.bom_code, len(items))

    return {
        "bom_id": bom.id,
        "bom_code": bom.bom_code,
        "item_count": len(items),
        "message": f"导入成功，共 {len(items)} 条物料",
    }


# ----------------------------------------------------------
# 辅助函数
# ----------------------------------------------------------

def _get_cell(df: pd.DataFrame, mapping: dict, field: str, row_idx: int, default: str = "") -> str:
    """安全获取单元格值（字符串）"""
    col = mapping.get(field, -1)
    if col < 0 or col >= len(df.columns):
        return default
    val = df.iloc[row_idx, col]
    return str(val).strip() if pd.notna(val) else default


def _get_float(mapping: dict, df: pd.DataFrame, field: str, row_idx: int, default: float = 1.0) -> float:
    """安全获取单元格值（浮点数）"""
    col = mapping.get(field, -1)
    if col < 0 or col >= len(df.columns):
        return default
    val = df.iloc[row_idx, col]
    if pd.isna(val):
        return default
    try:
        return float(str(val).strip().replace(",", ""))
    except (ValueError, TypeError):
        return default


def _get_int(mapping: dict, df: pd.DataFrame, field: str, row_idx: int, default: int = 1) -> int:
    """安全获取单元格值（整数）"""
    col = mapping.get(field, -1)
    if col < 0 or col >= len(df.columns):
        return default
    val = df.iloc[row_idx, col]
    if pd.isna(val):
        return default
    try:
        return int(float(str(val).strip()))
    except (ValueError, TypeError):
        return default