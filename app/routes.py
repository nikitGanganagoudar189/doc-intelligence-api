from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.anomaly import detect_anomaly
from app.database import get_db
from app.extractor import extract_document_data
from app.models import DocumentRecord
from app.schemas import AnomalyResult, DocumentAnalysisResponse, ExtractedDocumentData

router = APIRouter(tags=["documents"])


@router.post("/documents/analyze", response_model=DocumentAnalysisResponse)
async def analyze_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    filename = file.filename or "uploaded_document"
    size_bytes = len(content)

    try:
        extracted = extract_document_data(
            file_bytes=content,
            filename=filename,
            content_type=file.content_type,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Document extraction failed: {exc}")

    history = db.query(DocumentRecord).all()
    anomaly = detect_anomaly(
        size_bytes=size_bytes,
        extracted=extracted,
        history=history,
    )

    record = DocumentRecord(
        filename=filename,
        content_type=file.content_type,
        size_bytes=size_bytes,
        document_type=extracted.document_type,
        vendor_or_issuer=extracted.vendor_or_issuer,
        document_date=extracted.document_date,
        total_amount=extracted.total_amount,
        currency=extracted.currency,
        line_item_count=extracted.line_item_count,
        summary=extracted.summary,
        is_anomaly=anomaly.is_anomaly,
        anomaly_score=anomaly.anomaly_score,
        risk_level=anomaly.risk_level,
        anomaly_reason=anomaly.reason,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return DocumentAnalysisResponse(
        id=record.id,
        filename=record.filename,
        content_type=record.content_type,
        size_bytes=record.size_bytes,
        extracted=ExtractedDocumentData(
            document_type=record.document_type,
            vendor_or_issuer=record.vendor_or_issuer,
            document_date=record.document_date,
            total_amount=record.total_amount,
            currency=record.currency,
            line_item_count=record.line_item_count,
            summary=record.summary,
        ),
        anomaly=AnomalyResult(
            is_anomaly=record.is_anomaly,
            anomaly_score=record.anomaly_score,
            risk_level=record.risk_level,
            reason=record.anomaly_reason,
        ),
        created_at=record.created_at,
    )
