from dataclasses import dataclass, asdict
from datetime import date
from typing import Optional, List
import enum

from dataclasses_json import dataclass_json
from sqlalchemy import String, Float, Date, Enum as SqlEnum, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, declarative_base
from sqlalchemy.types import TypeDecorator

Base = declarative_base()


class ReceiptStatus(str, enum.Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"
    REVERSED = "Reversed"


@dataclass
class BATCustomerModel:
    """Represents a customer suggestion with confidence score."""
    name: str
    confidence: float

    def to_dict(self) -> dict:
        return {"name": self.name, "confidence": self.confidence}


class BATCustomerModelDbType(TypeDecorator):
    """Custom SQLAlchemy type for storing a list of BATCustomerModel as JSON."""
    impl = JSON

    def process_bind_param(self, value, dialect):
        if isinstance(value, list):
            return [v.to_dict() if hasattr(v, "to_dict") else v for v in value]
        return value

    def process_result_value(self, value, dialect):
        if isinstance(value, list):
            return [BATCustomerModel(**v) for v in value]
        return value


@dataclass_json
@dataclass
class Receipt(Base):
    """Represents a payment receipt."""
    __tablename__ = "receipts"

    id: Mapped[str] = mapped_column("ID", String(100), primary_key=True, nullable=False)
    customer_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    date_created: Mapped[date] = mapped_column("DATE_CREATED", Date, nullable=False)

    # We'll store the rounded amount, but also track the adjustment
    amount: Mapped[float] = mapped_column("AMOUNT", Float, nullable=False)
    narration: Mapped[Optional[str]] = mapped_column("NARRATION", Text, nullable=True)
    company_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    currency: Mapped[str] = mapped_column("CURRENCY", String(10), nullable=False, default="INR")
    source: Mapped[Optional[str]] = mapped_column("SOURCE", String(50), nullable=True)
    external_id: Mapped[Optional[str]] = mapped_column("EXTERNAL_ID", String(100), nullable=True)
    customer_suggestions: Mapped[List[BATCustomerModel]] = mapped_column(
        "CUSTOMER_SUGGESTIONS", BATCustomerModelDbType, nullable=False, default=list
    )
    status: Mapped[ReceiptStatus] = mapped_column(
        SqlEnum(ReceiptStatus), default=ReceiptStatus.ACTIVE
    )
    posted_amount: Mapped[float] = mapped_column("POSTED_AMOUNT", Float, default=0.0)
    adjusted_amount: Mapped[float] = mapped_column("ADJUSTED_AMOUNT", Float, default=0.0)
    remaining_amount: Mapped[float] = mapped_column("REMAINING_AMOUNT", Float, default=0.0)

    def __post_init__(self):
        """
        Ensure adjusted_amount is set based on the difference between
        the original intended amount (if provided) and the stored amount.
        """
        # If adjusted_amount is not manually set, derive it as difference from nearest rounded amount
        if self.adjusted_amount == 0.0:
            rounded_amt = round(self.amount, 2)  # Store rounded
            diff = round(self.amount - rounded_amt, 2)
            self.amount = rounded_amt
            self.adjusted_amount = diff

        # Also compute remaining amount initially
        self.update_remaining_amount()

    def derive_posted_amount(self) -> float:
        """Recalculate total posted amount based on linked postings."""
        total_posted = 0.0
        if hasattr(self, "receipt_postings") and self.receipt_postings:
            total_posted = sum(posting.posted_amount for posting in self.receipt_postings)
        self.posted_amount = total_posted
        return total_posted

    def derive_adjusted_amount(self) -> float:
        """Recalculate total adjusted amount based on linked adjustments."""
        total_adjusted = 0.0
        if hasattr(self, "receipt_adjustments") and self.receipt_adjustments:
            total_adjusted = sum(adjustment.adjusted_amount for adjustment in self.receipt_adjustments)
        self.adjusted_amount = total_adjusted
        return total_adjusted

    def update_remaining_amount(self) -> float:
        """Recalculate the remaining amount after postings and adjustments."""
        self.remaining_amount = round(self.amount - self.posted_amount - self.adjusted_amount, 2)
        return self.remaining_amount

    def to_dict(self) -> dict:
        return asdict(self)
