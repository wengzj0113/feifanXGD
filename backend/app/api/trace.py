from fastapi import APIRouter, Depends, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import json
import io
import os

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import (
    DEBUG_TYPE_MAP, REPORT_TYPE_MAP,
    get_debug_type_name, get_report_type_name
)
from app.models.trace import DeviceTrace
from app.models.work_order import WorkOrder
from app.models.custom_demand import CustomDemand
from app.models.debug_record import DebugRecord
from app.models.work_record import WorkRecord
from app.core.exceptions import NotFoundException

router = APIRouter(prefix="/trace", tags=["设备追溯"])


@router.get("/detail/{device_serial}")
async def get_trace_detail(
    device_serial: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取设备追溯详情
    """
    # 查询工单
    wo = db.query(WorkOrder).filter(WorkOrder.device_serial == device_serial).first()
    if not wo:
        raise NotFoundException("设备")

    # 查询定制需求
    demand = db.query(CustomDemand).filter(CustomDemand.id == wo.demand_id).first()

    # 查询追溯记录
    trace = db.query(DeviceTrace).filter(DeviceTrace.device_serial == device_serial).first()

    # 查询调试记录（添加LIMIT限制，避免无界加载）
    debug_records = db.query(DebugRecord).filter(
        DebugRecord.device_serial == device_serial
    ).order_by(DebugRecord.debug_time.desc()).limit(200).all()

    # 查询报工记录（添加LIMIT限制，避免无界加载）
    work_records = db.query(WorkRecord).filter(
        WorkRecord.wo_id == wo.id
    ).order_by(WorkRecord.report_time.desc()).limit(200).all()

    return {
        "device_serial": device_serial,
        "customer_name": demand.customer_name if demand else None,
        "device_type": wo.device_type,
        "demand": {
            "demand_code": demand.demand_code if demand else None,
            "spec_param": json.loads(demand.spec_param) if demand and demand.spec_param else None,
            "design_require": demand.design_require if demand else None
        } if demand else None,
        "work_order": {
            "wo_code": wo.wo_code,
            "issue_time": wo.issue_time.isoformat() if wo.issue_time else None,
            "complete_time": wo.complete_time.isoformat() if wo.complete_time else None,
            "status": wo.status
        },
        "debug_records": [
            {
                "id": r.id,
                "debug_type": r.debug_type,
                "debug_type_name": get_debug_type_name(r.debug_type),
                "debug_time": r.debug_time.isoformat() if r.debug_time else None,
                "debug_result": r.debug_result,
                "debug_problem": r.debug_problem,
                "solve_method": r.solve_method
            }
            for r in debug_records
        ],
        "work_records": [
            {
                "id": r.id,
                "process_id": r.process_id,
                "report_type": r.report_type,
                "report_type_name": get_report_type_name(r.report_type) if r.report_type else "-",
                "good_qty": r.good_qty,
                "bad_qty": r.bad_qty,
                "bad_reason": r.bad_reason,
                "report_time": r.report_time.isoformat() if r.report_time else None
            }
            for r in work_records
        ],
        "delivery_info": {
            "delivery_time": trace.delivery_time.isoformat() if trace and trace.delivery_time else None,
            "delivery_address": trace.delivery_address if trace else None,
            "logistics_info": trace.logistics_info if trace else None
        } if trace else None
    }


@router.get("/export/{device_serial}")
async def export_trace_report(
    device_serial: str,
    format: Optional[str] = "json",
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    导出追溯报告
    - format=json: 返回JSON数据
    - format=pdf: 返回PDF文件
    """
    # 获取追溯详情
    wo = db.query(WorkOrder).filter(WorkOrder.device_serial == device_serial).first()
    if not wo:
        raise NotFoundException("设备")

    if format == "pdf":
        # 生成PDF
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import mm
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
        except ImportError:
            return {"error": "PDF生成库未安装"}

        # 获取数据
        demand = db.query(CustomDemand).filter(CustomDemand.id == wo.demand_id).first()
        debug_records = db.query(DebugRecord).filter(
            DebugRecord.device_serial == device_serial
        ).order_by(DebugRecord.debug_time.desc()).all()
        work_records = db.query(WorkRecord).filter(
            WorkRecord.wo_id == wo.id
        ).order_by(WorkRecord.report_time.desc()).all()
        trace_info = db.query(DeviceTrace).filter(DeviceTrace.device_serial == device_serial).first()

        # 创建PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=20*mm, bottomMargin=20*mm)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, alignment=1, spaceAfter=20)
        heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], fontSize=14, spaceAfter=10, spaceBefore=15)
        normal_style = styles['Normal']

        elements = []

        # 标题
        elements.append(Paragraph("设备追溯报告", title_style))
        elements.append(Spacer(1, 10*mm))

        # 基本信息
        elements.append(Paragraph("基本信息", heading_style))
        basic_data = [
            ["设备序列号", device_serial],
            ["工单编号", wo.wo_code],
            ["设备类型", wo.device_type],
            ["客户名称", demand.customer_name if demand else "-"],
            ["创建时间", wo.create_time.strftime("%Y-%m-%d %H:%M") if wo.create_time else "-"],
        ]
        basic_table = Table(basic_data, colWidths=[80*mm, 90*mm])
        basic_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(basic_table)

        # 调试记录
        if debug_records:
            elements.append(Paragraph("调试记录", heading_style))
            debug_data = [["调试类型", "调试时间", "调试结果", "问题描述"]]
            # Uses centralized DEBUG_TYPE_MAP from api_utils
            for r in debug_records[:10]:  # 最多显示10条
                debug_data.append([
                    DEBUG_TYPE_MAP.get(r.debug_type, r.debug_type or "-"),
                    r.debug_time.strftime("%Y-%m-%d") if r.debug_time else "-",
                    r.debug_result or "-",
                    (r.debug_problem[:30] + "...") if r.debug_problem and len(r.debug_problem) > 30 else (r.debug_problem or "-")
                ])
            debug_table = Table(debug_data, colWidths=[35*mm, 35*mm, 30*mm, 70*mm])
            debug_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(debug_table)

        # 报工记录
        if work_records:
            elements.append(Paragraph("报工记录", heading_style))
            report_data = [["工序", "报工类型", "合格数", "不良数", "报工时间"]]
            # Uses centralized REPORT_TYPE_MAP from api_utils
            for r in work_records[:10]:  # 最多显示10条
                report_data.append([
                    f"工序{r.process_id}" if r.process_id else "-",
                    get_report_type_name(r.report_type) if r.report_type else "-" if r.report_type else "-",
                    str(r.good_qty) if r.good_qty else "0",
                    str(r.bad_qty) if r.bad_qty else "0",
                    r.report_time.strftime("%Y-%m-%d %H:%M") if r.report_time else "-"
                ])
            report_table = Table(report_data, colWidths=[30*mm, 30*mm, 25*mm, 25*mm, 50*mm])
            report_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(report_table)

        # 交付信息
        if trace_info:
            elements.append(Paragraph("交付信息", heading_style))
            delivery_data = [
                ["交付时间", trace_info.delivery_time.strftime("%Y-%m-%d") if trace_info.delivery_time else "-"],
                ["交付地址", trace_info.delivery_address or "-"],
                ["物流信息", trace_info.logistics_info or "-"],
            ]
            delivery_table = Table(delivery_data, colWidths=[80*mm, 90*mm])
            delivery_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(delivery_table)

        # 页脚
        elements.append(Spacer(1, 20*mm))
        footer_text = f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 飞凡MES系统"
        elements.append(Paragraph(footer_text, normal_style))

        # 生成PDF
        doc.build(elements)
        buffer.seek(0)

        filename = f"追溯报告_{device_serial}_{datetime.now().strftime('%Y%m%d')}.pdf"
        return StreamingResponse(
            iter([buffer.getvalue()]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"}
        )
    else:
        # 返回JSON数据
        return await get_trace_detail(device_serial, current_user, db)
