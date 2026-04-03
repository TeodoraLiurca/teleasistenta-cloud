from sqlalchemy import Column, Integer, String, Boolean, Float
from database import Base

class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    p_id_cnp = Column(String(13), unique=True, nullable=False, index=True)

class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True, index=True)
    p_id_cnp = Column(String(13), nullable=False, index=True)
    val_ta_sys = Column(Integer, nullable=True)
    val_ta_dia = Column(Integer, nullable=True)
    val_puls = Column(Integer, nullable=True)
    val_temp_c = Column(Float, nullable=True)
    is_gaz_alert = Column(Boolean, default=False)
    sampling_rate = Column(Integer, nullable=False)

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    p_id_cnp = Column(String(13), nullable=False, index=True)
    alarm_status = Column(String, nullable=False, default="active")
    message = Column(String, nullable=False)
    notes = Column(String, nullable=True)