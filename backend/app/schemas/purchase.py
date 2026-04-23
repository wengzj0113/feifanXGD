from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class PurchaseOrderItemCreate(BaseModel):
    """采购订单明细创建"""
    part_id: Optional[int] = None
    part_code: Optional[str] = None
    part_name: Optional[str] = None
    spec: Optional[str] = None
    unit: str = "个"
    quantity: int = 1
    unit_price: int = 0
    remark: Optional[str] = None


class PurchaseOrderCreate(BaseModel):
    """采购订单创建"""
    supplier_id: Optional[int] = None
    supplier_name: Optional[str] = None
    po_type: str = "parts"
    order_date: Optional[str] = None
    expected_date: Optional[str] = None
    contact: Optional[str] = None
    phone: Optional[str] = None
    delivery_address: Optional[str] = None
    remark: Optional[str] = None
    items: List[PurchaseOrderItemCreate] = []


class PurchaseOrderUpdate(BaseModel):
    """采购订单更新"""
    id: int
    supplier_id: Optional[int] = None
    supplier_name: Optional[str] = None
    po_type: Optional[str] = None
    order_date: Optional[str] = None
    expected_date: Optional[str] = None
    actual_date: Optional[str] = None
    status: Optional[str] = None
    payment_status: Optional[str] = None
    contact: Optional[str] = None
    phone: Optional[str] = None
    delivery_address: Optional[str] = None
    remark: Optional[str] = None


class SupplierCreate(BaseModel):
    """供应商创建"""
    supplier_code: str
    name: str
    contact: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    products: Optional[str] = None
    remark: Optional[str] = None


class SupplierUpdate(BaseModel):
    """供应商更新"""
    id: int
    name: Optional[str] = None
    contact: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    products: Optional[str] = None
    status: Optional[str] = None
    remark: Optional[str] = None
