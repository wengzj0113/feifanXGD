"""
日期工具函数
"""
from datetime import date, datetime, timedelta
from typing import Optional, Union


def format_date(d: Optional[Union[date, datetime, str]], fmt: str = "%Y-%m-%d") -> str:
    """格式化日期为空字符串或指定格式的字符串"""
    if d is None:
        return ""
    if isinstance(d, datetime):
        return d.strftime(fmt)
    if isinstance(d, date):
        return d.strftime(fmt)
    if isinstance(d, str):
        return d
    return str(d)


def format_datetime(dt: Optional[datetime], fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """格式化日期时间为字符串"""
    if dt is None:
        return ""
    if isinstance(dt, datetime):
        return dt.strftime(fmt)
    return str(dt)


def parse_date(date_str: str) -> Optional[date]:
    """解析 YYYY-MM-DD 格式的日期字符串"""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def parse_datetime(dt_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime]:
    """解析日期时间字符串"""
    if not dt_str:
        return None
    try:
        return datetime.strptime(dt_str, fmt)
    except (ValueError, TypeError):
        return None


def is_overdue(d: Union[date, datetime, str], ref: Optional[date] = None) -> bool:
    """判断日期是否已逾期（早于参考日期）"""
    if d is None:
        return False
    if isinstance(d, datetime):
        d = d.date()
    elif isinstance(d, str):
        parsed = parse_date(d)
        if parsed is None:
            return False
        d = parsed
    ref_date = ref if ref else date.today()
    return d < ref_date


def get_days_between(start: date, end: date) -> int:
    """计算两个日期之间的天数（不包含起止日）"""
    if not start or not end:
        return 0
    delta = end - start
    return delta.days


def add_days(d: Union[date, datetime], days: int) -> Union[date, datetime]:
    """日期加指定天数"""
    if isinstance(d, datetime):
        return d + timedelta(days=days)
    return d + timedelta(days=days)


def start_of_day(d: Union[date, datetime]) -> datetime:
    """返回一天的开始（00:00:00）"""
    if isinstance(d, datetime):
        return d.replace(hour=0, minute=0, second=0, microsecond=0)
    return datetime.combine(d, datetime.min.time())


def end_of_day(d: Union[date, datetime]) -> datetime:
    """返回一天的结束（23:59:59）"""
    if isinstance(d, datetime):
        return d.replace(hour=23, minute=59, second=59, microsecond=999999)
    return datetime.combine(d, datetime.max.time())


def today() -> date:
    """返回当前日期"""
    return date.today()


def now() -> datetime:
    """返回当前日期时间"""
    return datetime.now()


def this_month_start() -> date:
    """返回当月第一天"""
    today_date = date.today()
    return today_date.replace(day=1)


def this_month_end() -> date:
    """返回当月最后一天"""
    today_date = date.today()
    if today_date.month == 12:
        return today_date.replace(day=31)
    next_month = today_date.replace(month=today_date.month + 1, day=1)
    return next_month - timedelta(days=1)
