from typing import List, Optional

from sqlalchemy import and_

from .object_repository import ObjectRepository
from ..models.receipt import Receipt
from .. import query_manager


class ReceiptRepository:
    """
    Repository for managing Receipt data.
    """

    @classmethod
    def add_receipt(cls, receipt: Receipt) -> Receipt:
        """
        Add a new receipt to the database.
        """
        return ObjectRepository.insert_single_object(object_to_be_inserted=receipt)

    @classmethod
    def get_receipt_by_id(cls, receipt_id: str) -> Optional[Receipt]:
        """
        Fetch a receipt by its ID.
        """
        return ObjectRepository.get_object_by_id(model=Receipt, object_id=receipt_id)

    @classmethod
    def get_all_receipts(cls, limit: int = None, offset: int = None) -> List[Receipt]:
        """
        Fetch all receipts, optionally paginated.
        """
        filters = None  # no filters, fetch all
        return query_manager.query_with_filter(model=Receipt, filters=filters, limit=limit, offset=offset)

    @classmethod
    def delete_receipt(cls, receipt_id: str) -> Optional[Receipt]:
        """
        Delete a receipt by its ID. Returns the deleted receipt, or None if not found.
        """
        receipt = cls.get_receipt_by_id(receipt_id)
        if receipt:
            return ObjectRepository.delete_single_object(object_to_be_deleted=receipt)
        return None
