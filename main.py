from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field
from typing import Optional, Literal
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Patient, Measurement, Alert

app = FastAPI()

Base.metadata.create_all(bind=engine)

# =========================
# MODELE Pydantic
# =========================

class PatientCreate(BaseModel):
    p_id_cnp: str = Field(min_length=13, max_length=13)

class MeasurementCreate(BaseModel):
    p_id_cnp: str = Field(min_length=13, max_length=13)
    val_ta_sys: Optional[int] = Field(default=None, ge=20, le=300)
    val_ta_dia: Optional[int] = Field(default=None, ge=20, le=300)
    val_puls: Optional[int] = Field(default=None, ge=40, le=200)
    val_temp_c: Optional[float] = Field(default=None, ge=30.0, le=45.0)
    is_gaz_alert: Optional[bool] = False
    sampling_rate: int = Field(ge=1, le=600)

class AlertResolve(BaseModel):
    alarm_status: Literal["active", "seen", "resolved"]
    notes: Optional[str] = ""

# =========================
# RUTE
# =========================

@app.get("/")
async def root():
    return {"message": "Cloud + PostgreSQL merge!"}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/patients")
async def create_patient(payload: PatientCreate, db: Session = Depends(get_db)):
    existing = db.query(Patient).filter(Patient.p_id_cnp == payload.p_id_cnp).first()
    if existing:
        return {"error": "Pacientul există deja"}

    patient = Patient(p_id_cnp=payload.p_id_cnp)
    db.add(patient)
    db.commit()
    db.refresh(patient)

    return {
        "id": patient.id,
        "p_id_cnp": patient.p_id_cnp
    }

@app.get("/patients")
async def list_patients(db: Session = Depends(get_db)):
    patients = db.query(Patient).all()
    return [
        {
            "id": p.id,
            "p_id_cnp": p.p_id_cnp
        }
        for p in patients
    ]

@app.post("/measurements")
async def create_measurement(payload: MeasurementCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.p_id_cnp == payload.p_id_cnp).first()
    if not patient:
        return {"error": "Pacientul nu există"}

    measurement = Measurement(
        p_id_cnp=payload.p_id_cnp,
        val_ta_sys=payload.val_ta_sys,
        val_ta_dia=payload.val_ta_dia,
        val_puls=payload.val_puls,
        val_temp_c=payload.val_temp_c,
        is_gaz_alert=payload.is_gaz_alert,
        sampling_rate=payload.sampling_rate
    )
    db.add(measurement)
    db.commit()
    db.refresh(measurement)

    created_alerts = []

    if payload.is_gaz_alert:
        alert = Alert(
            p_id_cnp=payload.p_id_cnp,
            alarm_status="active",
            message="Gaz detectat"
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        created_alerts.append({
            "id": alert.id,
            "message": alert.message
        })

    if payload.val_puls is not None and payload.val_puls > 120:
        alert = Alert(
            p_id_cnp=payload.p_id_cnp,
            alarm_status="active",
            message=f"Puls prea mare: {payload.val_puls}"
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        created_alerts.append({
            "id": alert.id,
            "message": alert.message
        })

    if payload.val_temp_c is not None and payload.val_temp_c > 38.5:
        alert = Alert(
            p_id_cnp=payload.p_id_cnp,
            alarm_status="active",
            message=f"Temperatură prea mare: {payload.val_temp_c}"
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        created_alerts.append({
            "id": alert.id,
            "message": alert.message
        })

    if payload.val_ta_sys is not None and payload.val_ta_sys < 80:
        alert = Alert(
            p_id_cnp=payload.p_id_cnp,
            alarm_status="active",
            message=f"Tensiune sistolică prea mică: {payload.val_ta_sys}"
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        created_alerts.append({
            "id": alert.id,
            "message": alert.message
        })

    return {
        "measurement_id": measurement.id,
        "alerts_created": created_alerts
    }

@app.get("/measurements")
async def list_measurements(db: Session = Depends(get_db)):
    measurements = db.query(Measurement).all()
    return [
        {
            "id": m.id,
            "p_id_cnp": m.p_id_cnp,
            "val_ta_sys": m.val_ta_sys,
            "val_ta_dia": m.val_ta_dia,
            "val_puls": m.val_puls,
            "val_temp_c": m.val_temp_c,
            "is_gaz_alert": m.is_gaz_alert,
            "sampling_rate": m.sampling_rate
        }
        for m in measurements
    ]

@app.get("/alerts")
async def list_alerts(db: Session = Depends(get_db)):
    alerts = db.query(Alert).all()
    return [
        {
            "id": a.id,
            "p_id_cnp": a.p_id_cnp,
            "alarm_status": a.alarm_status,
            "message": a.message,
            "notes": a.notes
        }
        for a in alerts
    ]

@app.put("/alerts/{alert_id}")
async def update_alert(alert_id: int, payload: AlertResolve, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        return {"error": "Alarma nu există"}

    alert.alarm_status = payload.alarm_status
    alert.notes = payload.notes
    db.commit()
    db.refresh(alert)

    return {
        "id": alert.id,
        "alarm_status": alert.alarm_status,
        "notes": alert.notes
    }