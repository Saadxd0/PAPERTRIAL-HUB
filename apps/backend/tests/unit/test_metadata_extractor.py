import pytest
from app.models.document import DocumentType
from app.utils.metadata_extractor import InvoiceExtractor, ContractExtractor, extract_metadata


class TestInvoiceExtractor:
    def test_extract_invoice_number(self):
        extractor = InvoiceExtractor()
        content = "Invoice #: INV-2024-0042\nTotal: $5,000.00"
        result = extractor.extract(content, "pdf")
        assert result.get("invoice_number") == "INV-2024-0042"

    def test_extract_amount(self):
        extractor = InvoiceExtractor()
        content = "Total Amount: $12,500.50"
        result = extractor.extract(content, "pdf")
        assert result.get("amount") == "12,500.50"


class TestContractExtractor:
    def test_extract_contract_title(self):
        extractor = ContractExtractor()
        content = "SERVICE AGREEMENT\nThis agreement is between..."
        result = extractor.extract(content, "docx")
        assert "agreement" in result.get("contract_title", "").lower()


class TestExtractMetadata:
    def test_returns_dict(self):
        content = b"Invoice #: INV-001\nTotal: $100.00"
        result = extract_metadata(content, DocumentType.INVOICE, "pdf")
        assert isinstance(result, dict)
        assert result.get("extraction_method") == "rule_based_v1"
        assert result.get("file_type") == "pdf"

    def test_generic_extractor_word_count(self):
        content = b"Hello world this is a test document"
        result = extract_metadata(content, DocumentType.OTHER, "txt")
        assert result.get("word_count", 0) > 0
