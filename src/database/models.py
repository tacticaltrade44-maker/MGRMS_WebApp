import enum
from datetime import datetime
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    Enum as SAEnum,
    DateTime,
    DECIMAL,
    ForeignKey,
    JSON,
    Text,
    Boolean,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class UserStatus(enum.Enum):
    ACTIVE = "Active"
    POSTED_OUT = "Posted Out"


class UserRole(enum.Enum):
    ADMIN = "Admin"
    DUTY_NCO = "Duty NCO"


class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    No = Column(String(10), unique=True, nullable=False)
    Rank = Column(String(50))
    Name = Column(String(100))
    Unit = Column(String(100))
    posting_in_date = Column(Date)
    posting_out_date = Column(Date)
    status = Column(SAEnum(UserStatus), nullable=False)
    alias = Column(String(50), unique=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Rooms(Base):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True, autoincrement=True)
    floor_no = Column(String(10))
    block_name = Column(String(100))
    rank_category = Column(String(50))
    room_bed_label = Column(String(100))
    occupied_labels = Column(JSON)
    room_no = Column(String(50))
    room_no_display = Column(String(50))
    no_of_bed = Column(Integer)
    bed_no = Column(String(50))
    bed_no_display = Column(String(50))
    bed_type = Column(String(50))
    room_type = Column(String(50))
    room_cat = Column(String(100))
    status = Column(String(50), default="Available")
    is_admin_quota = Column(Boolean, default=False)
    maintenance_start = Column(DateTime)
    maintenance_end = Column(DateTime)
    remarks = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    bookings = relationship("VisitorBookingRooms", back_populates="room")


class Charges(Base):
    __tablename__ = "charges"
    id = Column(Integer, primary_key=True, autoincrement=True)
    rank_category = Column(String(50), nullable=False)
    room_type = Column(String(50), nullable=False)
    room_charge = Column(DECIMAL(10, 2), nullable=False)
    linen_charge = Column(DECIMAL(10, 2), nullable=False)
    luggage_charge = Column(DECIMAL(10, 2), nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Visitors(Base):
    __tablename__ = "visitors"
    personnel_no = Column(String(30), primary_key=True)
    full_name = Column(String(100), nullable=False)
    rank_category = Column(String(50))
    rank = Column(String(50))
    service_state = Column(String(50))
    service_category = Column(String(50))
    unit = Column(String(100))
    icard_no = Column(String(50))
    mobile_no = Column(String(15))
    barcode_value = Column(String(100), unique=True)
    photo_path = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    bookings = relationship("VisitorBooking", back_populates="visitor")


class BookingType(enum.Enum):
    IMMEDIATE = "immediate"
    ADVANCE = "advance"


class VisitorBooking(Base):
    __tablename__ = "visitor_booking"
    id = Column(Integer, primary_key=True, autoincrement=True)
    token_no = Column(String(50))
    personnel_no = Column(String(30), ForeignKey("visitors.personnel_no"))
    booking_for = Column(String(100))
    booking_type = Column(SAEnum(BookingType))
    occupied_labels = Column(Text)
    room_cat = Column(String(50))
    check_in = Column(DateTime, default=datetime.utcnow)
    check_out = Column(DateTime)
    expected_vacant_time = Column(DateTime)
    booking_status = Column(String(50))
    current_status = Column(String(50))
    no_of_linen = Column(Integer)
    linen_charges = Column(DECIMAL(10, 2))
    no_of_luggage = Column(Integer)
    luggage_charges = Column(DECIMAL(10, 2))
    penalty_reason = Column(String(255))
    penalty_charges = Column(DECIMAL(10, 2))
    total_charges = Column(DECIMAL(10, 2))
    remarks = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    booked_by = Column(String(100))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    occupied_labels_search = Column(String(255))
    temp_out_start = Column(DateTime)
    temp_out_end = Column(DateTime)
    temp_out_purpose = Column(String(100))

    visitor = relationship("Visitors", back_populates="bookings")
    dependents = relationship("VisitorDependents", back_populates="booking")
    rooms = relationship("VisitorBookingRooms", back_populates="booking")


class DependentCard(enum.Enum):
    YES = "Yes"
    NO = "No"


class Gender(enum.Enum):
    MALE = "Male"
    FEMALE = "Female"
    OTHER = "Other"


class VisitorDependents(Base):
    __tablename__ = "visitor_dependents"
    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey("visitor_booking.id"))
    dependent_card = Column(SAEnum(DependentCard))
    aadhaar = Column(String(12))
    full_name = Column(String(100), nullable=False)
    relation = Column(String(50))
    age = Column(Integer)
    gender = Column(SAEnum(Gender))
    remarks = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    booking = relationship("VisitorBooking", back_populates="dependents")


class VisitorBookingRooms(Base):
    __tablename__ = "visitor_booking_rooms"
    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey("visitor_booking.id"))
    room_id = Column(Integer, ForeignKey("rooms.id"))
    room_label = Column(String(100))

    booking = relationship("VisitorBooking", back_populates="rooms")
    room = relationship("Rooms", back_populates="bookings")
