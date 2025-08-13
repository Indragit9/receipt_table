from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date
import uuid

from models.receipt import Base, Receipt, ReceiptStatus, BATCustomerModel
from repositories.receipt_repository import ReceiptRepository


def get_session():
    engine = create_engine("sqlite:///receipt.db", echo=False)  # fixed trailing colon
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()


def test_add_and_get_receipt():
    session = get_session()
    repo = ReceiptRepository(session)

    # original intended amount
    original_amount = 4999.7

    receipt = Receipt(
        id=str(uuid.uuid4()),
        customer_id=None,
        date_created=date.today(),
        amount=original_amount,
        narration="Payment received via PG",
        company_id="COMP123",
        currency="USD",
        source="PG",
        external_id="PG_12345",
        customer_suggestions=[
            BATCustomerModel(name="John Doe", confidence=0.95),
            BATCustomerModel(name="Jane Smith", confidence=0.85)
        ],
        status=ReceiptStatus.ACTIVE,
        posted_amount=2000.0
        # NO adjusted_amount here, it will be auto-calculated
    )

    saved_receipt = repo.add_receipt(receipt)
    session.commit()  # persist to DB
    assert saved_receipt.id == receipt.id

    fetched_receipt = repo.get_receipt_by_id(receipt.id)
    assert fetched_receipt is not None

    # Validate adjusted amount math
    expected_stored_amount = round(original_amount, 2)
    expected_adjusted = round(expected_stored_amount - original_amount, 2)

    assert fetched_receipt.amount == expected_stored_amount
    assert round(fetched_receipt.adjusted_amount, 2) == expected_adjusted

    # Check remaining amount calculation
    fetched_receipt.update_remaining_amount()
    expected_remaining = round(fetched_receipt.amount - fetched_receipt.posted_amount - fetched_receipt.adjusted_amount, 2)
    assert fetched_receipt.remaining_amount == expected_remaining



if __name__ == "__main__":
    test_add_and_get_receipt()
    print("All tests passed!")
