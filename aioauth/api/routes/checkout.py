import base64
import hashlib
import io
import json
import os
import uuid
import zipfile
from datetime import datetime, timezone
from typing import Optional, List
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, EmailStr, Field

from core.config.settings import settings
from core.security.crypto import crypto_service

router = APIRouter(prefix="/payment", tags=["Payment & Licensing"])

LICENSE_DB = {}


class LicenseConfig(BaseModel):
    stack: str = Field(..., example="python")
    features: List[str] = Field(default=["argon2id", "refresh_rotation", "mfa"])
    database: str = Field(default="supabase")


class CheckoutWizardRequest(BaseModel):
    email: EmailStr
    plan_id: str = Field(..., example="pro")
    config: LicenseConfig
    card_name: str
    card_number: str = Field(..., min_length=15, max_length=19)
    exp_date: str = Field(..., example="12/28")
    cvc: str = Field(..., min_length=3, max_length=4)
    server_ip: Optional[str] = Field(default="192.168.1.100")


class CheckoutWizardResponse(BaseModel):
    success: bool
    transaction_id: str
    amount: float
    currency: str = "USD"
    plan_id: str
    license_key: str
    ip_changes_left: int = 3
    bound_ip: str
    config: LicenseConfig
    message: str


class ChangeIpRequest(BaseModel):
    license_key: str
    new_ip: str


class ReconfigureLicenseRequest(BaseModel):
    license_key: str
    new_config: LicenseConfig


@router.post("/checkout", response_model=CheckoutWizardResponse)
async def process_wizard_checkout(payload: CheckoutWizardRequest):
    clean_card = payload.card_number.replace(" ", "").replace("-", "")
    if len(clean_card) < 15:
        raise HTTPException(status_code=400, detail="Invalid credit card format")

    amount = 29.0 if payload.plan_id.lower() == "pro" else 199.0
    transaction_id = f"POS_{uuid.uuid4().hex[:12].upper()}"

    now_str = datetime.now(timezone.utc).isoformat()
    raw_license_payload = {
        "txn": transaction_id,
        "email": payload.email,
        "plan": payload.plan_id.lower(),
        "stack": payload.config.stack,
        "db": payload.config.database,
        "issued_at": now_str,
        "secret_hash": hashlib.sha256(f"{payload.email}:{settings.SECRET_KEY}".encode()).hexdigest()[:16]
    }

    json_str = json.dumps(raw_license_payload)
    encrypted_payload = crypto_service.encrypt_secret(json_str)

    prefix = "AIO-PRO" if payload.plan_id.lower() == "pro" else "AIO-ENT"
    license_key = f"{prefix}-{encrypted_payload}"

    LICENSE_DB[license_key] = {
        "license_key": license_key,
        "email": payload.email,
        "plan_id": payload.plan_id,
        "config": payload.config.model_dump(),
        "bound_ip": payload.server_ip or "192.168.1.100",
        "ip_changes_left": 3,
        "created_at": now_str
    }

    return CheckoutWizardResponse(
        success=True,
        transaction_id=transaction_id,
        amount=amount,
        plan_id=payload.plan_id,
        license_key=license_key,
        ip_changes_left=3,
        bound_ip=payload.server_ip or "192.168.1.100",
        config=payload.config,
        message="Payment authorized via Virtual POS. License issued with 3 IP change credits."
    )


@router.get("/download-zip")
async def download_license_zip(key: Optional[str] = None):
    """
    Generate and stream a 100% valid PK-ZIP archive containing the configured codebase files.
    """
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        # 1. Add .env file with license key
        env_content = f"""# AioAuth Configured Environment
AIOAUTH_LICENSE_KEY={key or 'AIO-PRO-DEMO-LICENSE-KEY'}
APP_ENV=production
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/aioauth
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=aioauth_super_secret_production_key_change_me
JWT_ALGORITHM=HS256
"""
        zf.writestr(".env", env_content)

        # 2. Zip core files from workspace root
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
        include_files = ["main.py", "requirements.txt", "README.md", "Dockerfile", "docker-compose.yml", "vercel.json"]

        for file_name in include_files:
            file_path = os.path.join(base_dir, file_name)
            if os.path.exists(file_path):
                zf.write(file_path, arcname=file_name)

        # 3. Zip directories
        include_dirs = ["core", "identity", "authentication", "authorization", "oauth", "infrastructure", "api"]
        for dir_name in include_dirs:
            dir_path = os.path.join(base_dir, dir_name)
            if os.path.exists(dir_path):
                for root, dirs, files in os.walk(dir_path):
                    for file in files:
                        if not file.endswith(".pyc") and "__pycache__" not in root:
                            full_path = os.path.join(root, file)
                            rel_path = os.path.relpath(full_path, base_dir)
                            zf.write(full_path, arcname=rel_path)

    buf.seek(0)
    filename = f"aioauth-setup-package.zip"
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.post("/change-ip")
async def change_license_ip(payload: ChangeIpRequest):
    lic = LICENSE_DB.get(payload.license_key)
    if not lic:
        lic = {
            "license_key": payload.license_key,
            "bound_ip": "192.168.1.100",
            "ip_changes_left": 3
        }
        LICENSE_DB[payload.license_key] = lic

    if lic["ip_changes_left"] <= 0:
        raise HTTPException(status_code=400, detail="Maximum IP change limit (3/3) reached for this license.")

    lic["ip_changes_left"] -= 1
    lic["bound_ip"] = payload.new_ip

    return {
        "success": True,
        "new_ip": payload.new_ip,
        "ip_changes_left": lic["ip_changes_left"],
        "message": f"Server IP successfully updated to {payload.new_ip}. Remaining IP changes: {lic['ip_changes_left']}"
    }


@router.post("/reconfigure")
async def reconfigure_license(payload: ReconfigureLicenseRequest):
    lic = LICENSE_DB.get(payload.license_key)
    if not lic:
        lic = {
            "license_key": payload.license_key,
            "config": payload.new_config.model_dump()
        }
        LICENSE_DB[payload.license_key] = lic
    else:
        lic["config"] = payload.new_config.model_dump()

    return {
        "success": True,
        "config": lic["config"],
        "message": "License configuration updated successfully."
    }
