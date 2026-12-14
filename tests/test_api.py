from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
import pytest

from app import extractor
from app.main import app
from app.schemas import ExtractedDocumentData

client = TestClient(app)


def _make_mock_client(response):
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = response
    return mock_client


def test_extract_document_data_uses_parsed_response():
    expected = ExtractedDocumentData.model_construct()
    fake_response = SimpleNamespace(parsed=expected, text=None)

    with patch.object(extractor, "_get_client", return_value=_make_mock_client(fake_response)):
        result = extractor.extract_document_data(b"sample pdf bytes", "invoice.pdf", "application/pdf")

    assert result is expected


def test_extract_document_data_raises_on_empty_text():
    fake_response = SimpleNamespace(parsed=None, text="")

    with patch.object(extractor, "_get_client", return_value=_make_mock_client(fake_response)):
        with pytest.raises(ValueError, match="empty response"):
            extractor.extract_document_data(b"sample pdf bytes", "invoice.pdf", "application/pdf")


def test_docs_endpoint_available():
    response = client.get("/docs")
    assert response.status_code == 200
