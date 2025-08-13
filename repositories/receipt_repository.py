from sqlalchemy.orm import Session
from models.receipt import Receipt
from sqlalchemy.exc import SQLAlchemyError


class ReceiptRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_receipt(self, receipt: Receipt):
        """Add a new receipt to the database."""
        self.session.add(receipt)
        self.session.flush()  # Populate receipt.id
        return receipt

    def get_receipt_by_id(self, receipt_id: int):
        """Fetch a receipt by its ID."""
        return self.session.query(Receipt).filter(Receipt.id == receipt_id).first()

    def get_all_receipts(self, limit=None, offset=None):
        """Fetch all receipts (optionally paginated)."""
        query = self.session.query(Receipt)
        if limit:
            query = query.limit(limit)
        if offset:
            query = query.offset(offset)
        return query.all()

    def delete_receipt(self, receipt_id: int):
        """Delete a receipt by its ID."""
        receipt = self.get_receipt_by_id(receipt_id)
        if receipt:
            self.session.delete(receipt)
            return receipt
        return None
