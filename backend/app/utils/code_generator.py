from datetime import datetime
from typing import Optional


class CodeGenerator:
    """Code generator for various entity types."""

    @staticmethod
    def generate_demand_code(sequence: int = 1) -> str:
        """Generate custom demand code: CD+YYYYMMDD+3位序号"""
        date_str = datetime.now().strftime("%Y%m%d")
        return f"CD{date_str}{sequence:03d}"

    @staticmethod
    def generate_wo_code(sequence: int = 1) -> str:
        """Generate work order code: WO+YYYYMMDD+3位序号"""
        date_str = datetime.now().strftime("%Y%m%d")
        return f"WO{date_str}{sequence:03d}"

    @staticmethod
    def generate_device_serial(sequence: int = 1) -> str:
        """Generate device serial number: SN+YYYYMMDD+3位序号"""
        date_str = datetime.now().strftime("%Y%m%d")
        return f"SN{date_str}{sequence:03d}"

    @staticmethod
    def generate_part_code(sequence: int = 1) -> str:
        """Generate part code: PART+YYYYMMDD+3位序号"""
        date_str = datetime.now().strftime("%Y%m%d")
        return f"PART{date_str}{sequence:03d}"

    @staticmethod
    def parse_code(code: str) -> dict:
        """Parse code to extract type and date."""
        if code.startswith("CD"):
            return {"type": "demand", "date": code[2:10], "sequence": code[10:]}
        elif code.startswith("WO"):
            return {"type": "work_order", "date": code[2:10], "sequence": code[10:]}
        elif code.startswith("SN"):
            return {"type": "device", "date": code[2:10], "sequence": code[10:]}
        elif code.startswith("PART"):
            return {"type": "part", "date": code[4:12], "sequence": code[12:]}
        return {"type": "unknown"}


def get_next_sequence(db, table: str, date_str: str) -> int:
    """Get next sequence number for today."""
    # This would query the database for the max sequence used today
    # Simplified implementation
    return 1
