from typing import List, Optional
import numpy as np
from sklearn.ensemble import IsolationForest

from app.models import DocumentRecord
from app.schemas import AnomalyResult, ExtractedDocumentData


DOC_TYPE_MAP = {
    "invoice": 1.0,
    "receipt": 2.0,
    "contract": 3.0,
    "report": 4.0,
    "other": 5.0,
}


def _encode_doc_type(doc_type: Optional[str]) -> float:
    if not doc_type:
        return 5.0
    return DOC_TYPE_MAP.get(doc_type.strip().lower(), 5.0)


def _to_feature_vector(
    size_bytes: int,
    extracted: ExtractedDocumentData,
) -> List[float]:
    amount = float(extracted.total_amount) if extracted.total_amount is not None else 0.0
    line_items = float(extracted.line_item_count or 0)
    doc_code = _encode_doc_type(extracted.document_type)
    log_size = float(np.log1p(max(size_bytes, 0)))
    log_amount = float(np.log1p(max(amount, 0.0)))
    return [log_size, log_amount, line_items, doc_code]


def detect_anomaly(
    size_bytes: int,
    extracted: ExtractedDocumentData,
    history: List[DocumentRecord],
) -> AnomalyResult:
    reasons: List[str] = []
    amount = extracted.total_amount

    if amount is not None and amount < 0:
        reasons.append("Negative monetary total detected")
    if amount is not None and amount >= 100_000:
        reasons.append(f"High monetary total ({amount:.2f})")
    if size_bytes > 10 * 1024 * 1024:
        reasons.append(f"Unusually large file size ({size_bytes} bytes)")

    if len(history) < 6:
        is_anomaly = len(reasons) > 0
        risk_level = (
            "high"
            if (amount is not None and (amount < 0 or amount >= 250_000))
            else ("medium" if is_anomaly else "low")
        )
        score = -0.35 if is_anomaly else 0.15
        reason_text = (
            "; ".join(reasons)
            if reasons
            else "Baseline check normal (insufficient history for IsolationForest)"
        )
        return AnomalyResult(
            is_anomaly=is_anomaly,
            anomaly_score=round(score, 4),
            risk_level=risk_level,
            reason=reason_text,
        )

    X_train = np.array(
        [
            _to_feature_vector(
                rec.size_bytes,
                ExtractedDocumentData(
                    document_type=rec.document_type,
                    vendor_or_issuer=rec.vendor_or_issuer,
                    document_date=rec.document_date,
                    total_amount=rec.total_amount,
                    currency=rec.currency,
                    line_item_count=rec.line_item_count,
                    summary=rec.summary,
                ),
            )
            for rec in history
        ],
        dtype=float,
    )
    x_current = np.array([_to_feature_vector(size_bytes, extracted)], dtype=float)

    model = IsolationForest(
        n_estimators=100,
        contamination="auto",
        random_state=42,
    )
    model.fit(X_train)

    pred = int(model.predict(x_current)[0])
    raw_score = float(model.decision_function(x_current)[0])

    if pred == -1 and not reasons:
        reasons.append("Outlier pattern across document size, amount, or structure (IsolationForest)")

    is_anomaly = (pred == -1) or (amount is not None and amount < 0)

    if raw_score < -0.15 or (amount is not None and amount < 0):
        risk_level = "high"
    elif is_anomaly or raw_score < 0.0:
        risk_level = "medium"
    else:
        risk_level = "low"

    return AnomalyResult(
        is_anomaly=is_anomaly,
        anomaly_score=round(raw_score, 4),
        risk_level=risk_level,
        reason="; ".join(reasons) if reasons else "Normal document pattern",
    )
