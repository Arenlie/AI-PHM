from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, Index
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(64), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(32), default="user")

class UserPermission(Base):
    __tablename__ = "user_permissions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    permission = Column(String(128), nullable=False)

class ExtensionPage(Base):
    __tablename__ = "extension_pages"
    id = Column(Integer, primary_key=True)
    code = Column(String(128), unique=True, nullable=False)
    name = Column(String(128), nullable=False)
    icon = Column(String(32), default="🧩")
    description = Column(Text, default="")
    route = Column(String(255), nullable=False)
    target = Column(String(32), default="_self")
    enabled = Column(Boolean, default=True)
    required_permission = Column(String(128), nullable=False)
    sort_order = Column(Integer, default=100)

class HMDevice(Base):
    __tablename__ = "hm_devices"
    id = Column(Integer, primary_key=True)
    device_id = Column(String(64), unique=True, nullable=False)
    name = Column(String(128), nullable=False)
    device_type = Column(String(64), nullable=False)
    plant = Column(String(128), default="AII-PHM 工厂")
    location = Column(String(128), default="")
    status = Column(String(32), default="normal")
    health_score = Column(Float, default=95)
    current_fault_type = Column(String(64), default="none")
    current_fault_stage = Column(String(32), default="none")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

class HMComponent(Base):
    __tablename__ = "hm_components"
    id = Column(Integer, primary_key=True)
    device_id = Column(String(64), nullable=False)
    component_id = Column(String(64), nullable=False)
    name = Column(String(128), nullable=False)
    component_type = Column(String(64), nullable=False)
    sort_order = Column(Integer, default=10)

class HMSensorPoint(Base):
    __tablename__ = "hm_sensor_points"
    id = Column(Integer, primary_key=True)
    point_id = Column(String(64), unique=True, nullable=False)
    device_id = Column(String(64), nullable=False)
    component_id = Column(String(64), nullable=False)
    name = Column(String(128), nullable=False)
    signal_type = Column(String(64), default="vibration")
    unit = Column(String(32), default="mm/s")
    direction = Column(String(16), default="X")
    enabled = Column(Boolean, default=True)
    sort_order = Column(Integer, default=10)

class HMFeatureRecord(Base):
    __tablename__ = "hm_feature_records"
    id = Column(Integer, primary_key=True)
    device_id = Column(String(64), nullable=False)
    point_id = Column(String(64), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    rms = Column(Float); peak = Column(Float); peak_to_peak = Column(Float); kurtosis = Column(Float)
    crest_factor = Column(Float); shape_factor = Column(Float); impulse_factor = Column(Float)
    freq_1x_amp = Column(Float); freq_2x_amp = Column(Float); freq_3x_amp = Column(Float)
    temperature = Column(Float); current = Column(Float); voltage = Column(Float); oil_particles = Column(Float)
    health_score = Column(Float); status = Column(String(32), default="normal")
    __table_args__ = (
        Index("idx_hm_feature_device_ts", "device_id", "timestamp"),
        Index("idx_hm_feature_point_ts", "point_id", "timestamp"),
        Index("idx_hm_feature_ts", "timestamp"),
    )

class HMWaveformArchive(Base):
    __tablename__ = "hm_waveform_archives"
    id = Column(Integer, primary_key=True)
    waveform_id = Column(String(64), unique=True, nullable=False)
    device_id = Column(String(64), nullable=False)
    point_id = Column(String(64), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    sample_rate = Column(Integer, default=32768)
    duration = Column(Float, default=0.1)
    file_path = Column(String(255), nullable=False)
    rms = Column(Float); peak = Column(Float); status = Column(String(32), default="normal")

class HMFaultEvent(Base):
    __tablename__ = "hm_fault_events"
    id = Column(Integer, primary_key=True)
    fault_id = Column(String(64), unique=True, nullable=False)
    device_id = Column(String(64), nullable=False)
    fault_type = Column(String(64), nullable=False)
    stage = Column(String(32), default="early")
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    description = Column(Text, default="")
    handled = Column(Boolean, default=False)
    handle_note = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
