"""
Call Logs API Routes.

View and manage call logs, transcripts, and analytics.
"""
import uuid
import csv
import io
import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import Call, Flow
from app.schemas.call import (
    CallResponse,
    CallListResponse,
    CallDetailResponse,
    TranscriptEntry,
    NLUResultSchema
)

logger = structlog.get_logger()

router = APIRouter()


@router.get("/", response_model=CallListResponse)
async def list_calls(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    flow_id: Optional[uuid.UUID] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_db)
):
    """
    List all calls with pagination and filtering.

    Args:
        page: Page number (1-indexed)
        limit: Items per page
        search: Search by phone number or transcript
        status: Filter by call status
        flow_id: Filter by flow ID
        start_date: Filter calls after this date
        end_date: Filter calls before this date
        db: Database session

    Returns:
        Paginated list of calls
    """
    logger.info("Listing calls", page=page, limit=limit)

    # Build query
    query = select(Call)

    # Apply filters
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Call.caller_number.ilike(search_term),
                Call.called_number.ilike(search_term),
                Call.call_sid.ilike(search_term)
            )
        )

    if status:
        query = query.where(Call.status == status)

    if flow_id:
        query = query.where(Call.flow_id == flow_id)

    if start_date:
        query = query.where(Call.start_time >= start_date)

    if end_date:
        query = query.where(Call.start_time <= end_date)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Apply pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit).order_by(Call.start_time.desc())

    # Execute query
    result = await db.execute(query)
    calls = result.scalars().all()

    return CallListResponse(
        calls=[CallResponse.model_validate(call) for call in calls],
        total=total,
        page=page,
        limit=limit
    )


@router.get("/{call_id}", response_model=CallDetailResponse)
async def get_call(
    call_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed call information including full transcript.

    Args:
        call_id: Call UUID
        db: Database session

    Returns:
        Call details with transcript and NLU results
    """
    logger.info("Getting call details", call_id=str(call_id))

    # Find call
    query = select(Call).where(Call.id == call_id)
    result = await db.execute(query)
    call = result.scalar_one_or_none()

    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    # Get flow name if available
    flow_name = None
    if call.flow_id:
        flow_query = select(Flow.name).where(Flow.id == call.flow_id)
        flow_result = await db.execute(flow_query)
        flow_name = flow_result.scalar_one_or_none()

    # Format transcript
    transcript = [
        TranscriptEntry(**entry) for entry in (call.transcript or [])
    ]

    # Format NLU results
    nlu_results = [
        NLUResultSchema(**result) for result in (call.nlu_results or [])
    ]

    return CallDetailResponse(
        call=CallResponse.model_validate(call),
        flow_name=flow_name,
        transcript=transcript,
        nlu_results=nlu_results
    )


@router.get("/export/csv")
async def export_calls_csv(
    status: Optional[str] = Query(default=None),
    flow_id: Optional[uuid.UUID] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_db)
):
    """
    Export calls to CSV.

    Args:
        status: Filter by call status
        flow_id: Filter by flow ID
        start_date: Filter calls after this date
        end_date: Filter calls before this date
        db: Database session

    Returns:
        CSV file
    """
    logger.info("Exporting calls to CSV")

    # Build query (same filters as list_calls)
    query = select(Call)

    if status:
        query = query.where(Call.status == status)

    if flow_id:
        query = query.where(Call.flow_id == flow_id)

    if start_date:
        query = query.where(Call.start_time >= start_date)

    if end_date:
        query = query.where(Call.start_time <= end_date)

    query = query.order_by(Call.start_time.desc())

    # Execute query
    result = await db.execute(query)
    calls = result.scalars().all()

    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow([
        "Call SID",
        "Session ID",
        "Caller Number",
        "Called Number",
        "Flow ID",
        "Start Time",
        "End Time",
        "Duration (seconds)",
        "Status",
        "End Reason"
    ])

    # Write data
    for call in calls:
        writer.writerow([
            call.call_sid,
            call.session_id,
            call.caller_number,
            call.called_number,
            str(call.flow_id) if call.flow_id else "",
            call.start_time.isoformat() if call.start_time else "",
            call.end_time.isoformat() if call.end_time else "",
            call.duration_seconds or "",
            call.status,
            call.end_reason or ""
        ])

    # Return CSV
    csv_content = output.getvalue()
    output.close()

    filename = f"calls_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.get("/stats/summary")
async def get_call_stats(
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get call statistics summary.

    Args:
        start_date: Filter calls after this date
        end_date: Filter calls before this date
        db: Database session

    Returns:
        Call statistics
    """
    logger.info("Getting call statistics")

    # Build base query
    query = select(Call)

    if start_date:
        query = query.where(Call.start_time >= start_date)

    if end_date:
        query = query.where(Call.start_time <= end_date)

    # Total calls
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total_calls = total_result.scalar()

    # Calls by status
    status_query = select(
        Call.status,
        func.count(Call.id).label('count')
    ).group_by(Call.status)

    if start_date:
        status_query = status_query.where(Call.start_time >= start_date)
    if end_date:
        status_query = status_query.where(Call.start_time <= end_date)

    status_result = await db.execute(status_query)
    calls_by_status = {row.status: row.count for row in status_result}

    # Average duration
    avg_duration_query = select(
        func.avg(Call.duration_seconds)
    ).where(Call.duration_seconds.isnot(None))

    if start_date:
        avg_duration_query = avg_duration_query.where(Call.start_time >= start_date)
    if end_date:
        avg_duration_query = avg_duration_query.where(Call.start_time <= end_date)

    avg_result = await db.execute(avg_duration_query)
    avg_duration = avg_result.scalar() or 0

    return {
        "total_calls": total_calls,
        "calls_by_status": calls_by_status,
        "average_duration_seconds": round(avg_duration, 2),
        "period": {
            "start": start_date.isoformat() if start_date else None,
            "end": end_date.isoformat() if end_date else None
        }
    }
