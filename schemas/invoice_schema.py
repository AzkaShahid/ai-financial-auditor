from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field
)


class InvoiceItem(BaseModel):

    model_config = ConfigDict(extra="forbid")

    description: str | None
    quantity: Decimal | None
    unit_price: Decimal | None
    amount: Decimal | None


class ExtractedInvoice(BaseModel):

    model_config = ConfigDict(extra="forbid")

    invoice_id: str | None
    vendor: str | None
    invoice_date: str | None
    currency: str | None

    items: list[InvoiceItem]

    subtotal: Decimal | None
    discount: Decimal | None
    tax_rate: Decimal | None
    tax_amount: Decimal | None
    total: Decimal | None

    source_pages: list[int] = Field(
        min_length=1
    )


class InvoiceExtractionResult(BaseModel):

    model_config = ConfigDict(extra="forbid")

    invoices: list[ExtractedInvoice]