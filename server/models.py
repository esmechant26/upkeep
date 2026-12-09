from datetime import datetime, timezone
from config import db, bcrypt


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(
        db.String(80), unique=True, nullable=False
    )
    password_hash = db.Column(db.String(128), nullable=False)

    assets = db.relationship(
        "Asset",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

    def check_password(self, password):
        return bcrypt.check_password_hash(
            self.password_hash, password
        )

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username
        }


class Asset(db.Model):
    __tablename__ = "assets"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    make = db.Column(db.String(80))
    model = db.Column(db.String(80))
    year = db.Column(db.Integer)
    usage = db.Column(db.Text)
    purchase_date = db.Column(db.Date)
    purchase_price = db.Column(db.Numeric(10, 2))
    notes = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    user = db.relationship(
        "User",
        back_populates="assets"
    )

    maintenance_records = db.relationship(
        "MaintenanceRecord",
        back_populates="asset",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "make": self.make,
            "model": self.model,
            "year": self.year,
            "usage": self.usage,
            "purchase_date": (
                self.purchase_date.isoformat()
                if self.purchase_date else None
            ),
            "purchase_price": (
                float(self.purchase_price)
                if self.purchase_price is not None else None
            ),
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
            "user_id": self.user_id
        }


class MaintenanceRecord(db.Model):
    __tablename__ = "maintenance_records"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    interval = db.Column(db.String(120))
    due_date = db.Column(db.Date)
    completed_date = db.Column(db.Date)
    cost = db.Column(db.Numeric(10, 2))

    status = db.Column(
        db.String(20),
        nullable=False,
        default="scheduled"
    )

    source = db.Column(
        db.String(20),
        nullable=False,
        default="manual"
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id"),
        nullable=False,
        index=True
    )

    asset = db.relationship(
        "Asset",
        back_populates="maintenance_records"
    )

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'scheduled', 'completed')",
            name="valid_maintenance_status"
        ),
        db.CheckConstraint(
            "source IN ('manual', 'ai')",
            name="valid_maintenance_source"
        ),
        db.CheckConstraint(
            "cost >= 0",
            name="nonnegative_maintenance_cost"
        ),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "interval": self.interval,
            "due_date": (
                self.due_date.isoformat()
                if self.due_date else None
            ),
            "completed_date": (
                self.completed_date.isoformat()
                if self.completed_date else None
            ),
            "cost": (
                float(self.cost)
                if self.cost is not None else None
            ),
            "status": self.status,
            "source": self.source,
            "created_at": self.created_at.isoformat(),
            "asset_id": self.asset_id
        }