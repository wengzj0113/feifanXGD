from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class SysDictType(Base):
    __tablename__ = "sys_dict_type"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dict_name = Column(String(50), nullable=False)
    dict_type = Column(String(50), nullable=False, unique=True)
    status = Column(Integer, default=1)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class SysDict(Base):
    __tablename__ = "sys_dict"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dict_type_id = Column(Integer, nullable=False)
    dict_label = Column(String(100), nullable=False)
    dict_value = Column(String(100), nullable=False)
    dict_sort = Column(Integer, default=0)
    status = Column(Integer, default=1)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
