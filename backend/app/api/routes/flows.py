"""
Flow Management API Routes.

CRUD operations for call flows.
"""
import uuid
import structlog
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, delete
from typing import List, Optional

from app.database import get_db
from app.models import Flow
from app.schemas.flow import (
    FlowCreate,
    FlowUpdate,
    FlowResponse,
    FlowListResponse
)

logger = structlog.get_logger()

router = APIRouter()


@router.get("/", response_model=FlowListResponse)
async def list_flows(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: Optional[str] = Query(default=None),
    is_active: Optional[bool] = Query(default=None),
    is_published: Optional[bool] = Query(default=None),
    db: AsyncSession = Depends(get_db)
):
    """
    List all flows with pagination and filtering.

    Args:
        page: Page number (1-indexed)
        limit: Items per page
        search: Search by name or description
        is_active: Filter by active status
        is_published: Filter by published status
        db: Database session

    Returns:
        Paginated list of flows
    """
    logger.info("Listing flows", page=page, limit=limit, search=search)

    # Build query
    query = select(Flow)

    # Apply filters
    if search:
        search_term = f"%{search}%"
        query = query.where(
            (Flow.name.ilike(search_term)) |
            (Flow.description.ilike(search_term))
        )

    if is_active is not None:
        query = query.where(Flow.is_active == is_active)

    if is_published is not None:
        query = query.where(Flow.is_published == is_published)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Apply pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit).order_by(Flow.updated_at.desc())

    # Execute query
    result = await db.execute(query)
    flows = result.scalars().all()

    return FlowListResponse(
        flows=[FlowResponse.model_validate(flow) for flow in flows],
        total=total,
        page=page,
        limit=limit
    )


@router.get("/{flow_id}", response_model=FlowResponse)
async def get_flow(
    flow_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific flow by ID.

    Args:
        flow_id: Flow UUID
        db: Database session

    Returns:
        Flow details
    """
    logger.info("Getting flow", flow_id=str(flow_id))

    query = select(Flow).where(Flow.id == flow_id)
    result = await db.execute(query)
    flow = result.scalar_one_or_none()

    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")

    return FlowResponse.model_validate(flow)


@router.post("/", response_model=FlowResponse, status_code=201)
async def create_flow(
    flow_data: FlowCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new flow.

    Args:
        flow_data: Flow creation data
        db: Database session

    Returns:
        Created flow
    """
    logger.info("Creating flow", name=flow_data.name)

    # Create flow instance
    flow = Flow(
        name=flow_data.name,
        description=flow_data.description,
        version=flow_data.version,
        definition=flow_data.definition,
        phone_numbers=flow_data.phone_numbers,
        is_active=True,
        is_published=False
    )

    db.add(flow)
    await db.commit()
    await db.refresh(flow)

    logger.info("Flow created", flow_id=str(flow.id), name=flow.name)

    return FlowResponse.model_validate(flow)


@router.put("/{flow_id}", response_model=FlowResponse)
async def update_flow(
    flow_id: uuid.UUID,
    flow_data: FlowUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update an existing flow.

    Args:
        flow_id: Flow UUID
        flow_data: Flow update data
        db: Database session

    Returns:
        Updated flow
    """
    logger.info("Updating flow", flow_id=str(flow_id))

    # Find flow
    query = select(Flow).where(Flow.id == flow_id)
    result = await db.execute(query)
    flow = result.scalar_one_or_none()

    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")

    # Update fields
    update_data = flow_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(flow, field, value)

    await db.commit()
    await db.refresh(flow)

    logger.info("Flow updated", flow_id=str(flow.id))

    return FlowResponse.model_validate(flow)


@router.delete("/{flow_id}", status_code=204)
async def delete_flow(
    flow_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a flow.

    Args:
        flow_id: Flow UUID
        db: Database session
    """
    logger.info("Deleting flow", flow_id=str(flow_id))

    # Find flow
    query = select(Flow).where(Flow.id == flow_id)
    result = await db.execute(query)
    flow = result.scalar_one_or_none()

    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")

    # Delete flow
    await db.delete(flow)
    await db.commit()

    logger.info("Flow deleted", flow_id=str(flow_id))


@router.post("/{flow_id}/publish", response_model=FlowResponse)
async def publish_flow(
    flow_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Publish a flow (make it available for calls).

    Args:
        flow_id: Flow UUID
        db: Database session

    Returns:
        Published flow
    """
    logger.info("Publishing flow", flow_id=str(flow_id))

    # Find flow
    query = select(Flow).where(Flow.id == flow_id)
    result = await db.execute(query)
    flow = result.scalar_one_or_none()

    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")

    # Publish flow
    flow.publish()

    await db.commit()
    await db.refresh(flow)

    logger.info("Flow published", flow_id=str(flow.id))

    return FlowResponse.model_validate(flow)


@router.post("/{flow_id}/unpublish", response_model=FlowResponse)
async def unpublish_flow(
    flow_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Unpublish a flow.

    Args:
        flow_id: Flow UUID
        db: Database session

    Returns:
        Unpublished flow
    """
    logger.info("Unpublishing flow", flow_id=str(flow_id))

    # Find flow
    query = select(Flow).where(Flow.id == flow_id)
    result = await db.execute(query)
    flow = result.scalar_one_or_none()

    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")

    # Unpublish flow
    flow.unpublish()

    await db.commit()
    await db.refresh(flow)

    logger.info("Flow unpublished", flow_id=str(flow.id))

    return FlowResponse.model_validate(flow)


@router.post("/{flow_id}/activate", response_model=FlowResponse)
async def activate_flow(
    flow_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Activate a flow.

    Args:
        flow_id: Flow UUID
        db: Database session

    Returns:
        Activated flow
    """
    query = select(Flow).where(Flow.id == flow_id)
    result = await db.execute(query)
    flow = result.scalar_one_or_none()

    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")

    flow.activate()
    await db.commit()
    await db.refresh(flow)

    return FlowResponse.model_validate(flow)


@router.post("/{flow_id}/deactivate", response_model=FlowResponse)
async def deactivate_flow(
    flow_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Deactivate a flow.

    Args:
        flow_id: Flow UUID
        db: Database session

    Returns:
        Deactivated flow
    """
    query = select(Flow).where(Flow.id == flow_id)
    result = await db.execute(query)
    flow = result.scalar_one_or_none()

    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")

    flow.deactivate()
    await db.commit()
    await db.refresh(flow)

    return FlowResponse.model_validate(flow)
