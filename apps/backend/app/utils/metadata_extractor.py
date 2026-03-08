"""
Metadata extraction module.
Implements rule-based extraction with a clean interface designed for future
replacement with OCR/AI-based extraction (e.g., Tesseract, GPT-4 Vision).
"""

import re
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from app.models.document import DocumentType


class BaseExtractor(ABC):
    """Base class for all document metadata extractors."""

    @abstractmethod
    def extract(self, content: str, file_type: str) -> Dict[str, Any]:
        raise NotImplementedError


class InvoiceExtractor(BaseExtractor):
    """Rule-based extractor for invoice documents."""

    PATTERNS = {
        "invoice_number": [
            r"invoice\s*#?\s*:?\s*([A-Z0-9\-]+)",
            r"inv\s*#?\s*:?\s*([A-Z0-9\-]+)",
            r"bill\s*#?\s*:?\s*([A-Z0-9\-]+)",
        ],
        "vendor": [
            r"from\s*:?\s*([A-Za-z\s&,\.]+?)(?:\n|invoice|date|total)",
            r"vendor\s*:?\s*([A-Za-z\s&,\.]+?)(?:\n|$)",
            r"supplier\s*:?\s*([A-Za-z\s&,\.]+?)(?:\n|$)",
        ],
        "date": [
            r"date\s*:?\s*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})",
            r"invoice\s+date\s*:?\s*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})",
            r"(\d{4}-\d{2}-\d{2})",
        ],
        "amount": [
            r"total\s*(?:amount)?\s*:?\s*\$?([\d,]+\.?\d*)",
            r"amount\s+due\s*:?\s*\$?([\d,]+\.?\d*)",
            r"grand\s+total\s*:?\s*\$?([\d,]+\.?\d*)",
        ],
        "currency": [
            r"(\$|USD|EUR|GBP|€|£)",
        ],
    }

    def extract(self, content: str, file_type: str) -> Dict[str, Any]:
        metadata = {}
        content_upper = content.upper()
        content_lower = content.lower()

        for field, patterns in self.PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, content_lower if field != "currency" else content, re.IGNORECASE)
                if match:
                    metadata[field] = match.group(1).strip()
                    break

        return metadata


class ContractExtractor(BaseExtractor):
    """Rule-based extractor for contract documents."""

    PATTERNS = {
        "effective_date": [
            r"effective\s+(?:as\s+of\s+)?date\s*:?\s*(\w+\s+\d{1,2},?\s+\d{4})",
            r"dated\s+(?:as\s+of\s+)?(\w+\s+\d{1,2},?\s+\d{4})",
            r"(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})",
        ],
        "parties": [
            r"between\s+([A-Za-z\s,\.]+?)\s+(?:and|&)\s+([A-Za-z\s,\.]+?)(?:\s*,|\s*\(|\s*\n)",
        ],
        "contract_title": [
            r"^([A-Z][A-Z\s]+(?:AGREEMENT|CONTRACT|TERMS|POLICY))",
            r"((?:service|employment|vendor|partnership|nda|non-disclosure)\s+agreement)",
        ],
        "duration": [
            r"term\s+of\s+(\d+\s+(?:month|year|day)s?)",
            r"duration\s*:?\s*(\d+\s+(?:month|year|day)s?)",
        ],
    }

    def extract(self, content: str, file_type: str) -> Dict[str, Any]:
        metadata = {}

        for field, patterns in self.PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, content, re.IGNORECASE | re.MULTILINE)
                if match:
                    if field == "parties" and match.lastindex and match.lastindex >= 2:
                        metadata["party_1"] = match.group(1).strip()
                        metadata["party_2"] = match.group(2).strip()
                    else:
                        metadata[field] = match.group(1).strip()
                    break

        return metadata


class GenericExtractor(BaseExtractor):
    """Generic extractor for forms and other documents."""

    def extract(self, content: str, file_type: str) -> Dict[str, Any]:
        metadata = {}

        # Extract dates
        date_matches = re.findall(r"\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}", content)
        if date_matches:
            metadata["dates_found"] = date_matches[:5]

        # Word count
        metadata["word_count"] = len(content.split())

        # Try to extract document title from first non-empty line
        lines = [line.strip() for line in content.split("\n") if line.strip()]
        if lines:
            metadata["first_line"] = lines[0][:200]

        return metadata


EXTRACTOR_MAP: Dict[DocumentType, BaseExtractor] = {
    DocumentType.INVOICE: InvoiceExtractor(),
    DocumentType.CONTRACT: ContractExtractor(),
    DocumentType.FORM: GenericExtractor(),
    DocumentType.COMPLIANCE: GenericExtractor(),
    DocumentType.PURCHASE_REQUEST: InvoiceExtractor(),
    DocumentType.OTHER: GenericExtractor(),
}


def extract_text_from_bytes(content: bytes, file_type: str) -> str:
    """
    Extract raw text from file bytes.
    Currently handles plain text and basic PDF text stream extraction.
    For production: integrate pdfplumber, python-docx, pytesseract here.
    """
    try:
        if file_type in ("pdf",):
            # Attempt naive PDF text extraction
            text = content.decode("latin-1", errors="ignore")
            # Extract text between stream markers (very basic)
            streams = re.findall(r"BT(.*?)ET", text, re.DOTALL)
            if streams:
                return " ".join(s.strip() for s in streams)
            return text
        elif file_type in ("docx", "doc"):
            # For DOCX: in production use python-docx
            return content.decode("utf-8", errors="ignore")
        else:
            return content.decode("utf-8", errors="ignore")
    except Exception:
        return ""


def extract_metadata(content: bytes, document_type: DocumentType, file_type: str) -> Dict[str, Any]:
    """Main entry point for metadata extraction."""
    text = extract_text_from_bytes(content, file_type)
    extractor = EXTRACTOR_MAP.get(document_type, GenericExtractor())
    metadata = extractor.extract(text, file_type)
    metadata["extraction_method"] = "rule_based_v1"
    metadata["file_type"] = file_type
    metadata["text_length"] = len(text)
    return metadata
