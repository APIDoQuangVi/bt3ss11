from datetime import datetime

from fastapi import FastAPI, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError

from database import SessionLocal, engine
from models import Base, MedicalDevice
from schemas import MedicalDeviceCreate

Base.metadata.create_all(bind=engine)

app = FastAPI()


def response(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.post("/devices", status_code=status.HTTP_201_CREATED)
def create_device(device: MedicalDeviceCreate, request: Request):
    db = SessionLocal()

    try:
        new_device = MedicalDevice(
            device_code=device.device_code,
            device_name=device.device_name,
            department=device.department,
            status=device.status
        )

        db.add(new_device)
        db.commit()
        db.refresh(new_device)

        return response(
            201,
            "Thêm thiết bị y tế thành công",
            None,
            {
                "id": new_device.id,
                "device_code": new_device.device_code,
                "device_name": new_device.device_name,
                "department": new_device.department,
                "status": new_device.status
            },
            str(request.url.path)
        )

    except IntegrityError:
        db.rollback()
        return response(
            400,
            "Device code already exists",
            "Bad Request",
            None,
            str(request.url.path)
        )

    except Exception:
        db.rollback()
        return response(
            500,
            "Database error",
            "Internal Server Error",
            None,
            str(request.url.path)
        )

    finally:
        db.close()


@app.get("/devices")
def get_all_devices(request: Request):
    db = SessionLocal()

    devices = db.query(MedicalDevice).all()

    data = []

    for device in devices:
        data.append({
            "id": device.id,
            "device_code": device.device_code,
            "device_name": device.device_name,
            "department": device.department,
            "status": device.status
        })

    db.close()

    return response(
        200,
        "Lấy danh sách thiết bị y tế thành công",
        None,
        data,
        str(request.url.path)
    )


@app.get("/devices/{device_id}")
def get_device(device_id: int, request: Request):
    db = SessionLocal()

    device = db.query(MedicalDevice).filter(
        MedicalDevice.id == device_id
    ).first()

    if device is None:
        db.close()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )

    result = response(
        200,
        "Lấy thông tin thiết bị y tế thành công",
        None,
        {
            "id": device.id,
            "device_code": device.device_code,
            "device_name": device.device_name,
            "department": device.department,
            "status": device.status
        },
        str(request.url.path)
    )

    db.close()

    return result