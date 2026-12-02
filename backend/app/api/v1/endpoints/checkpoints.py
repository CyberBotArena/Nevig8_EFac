
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.checkpoint import CheckpointResponse

from app.services.checkpoint_service import (
    CheckpointService,
    CheckpointNotFoundError,
    CheckpointInactiveError,
    InvalidCheckpointLocationError,
)


router = APIRouter(
    prefix="/checkpoints",
    tags=["QR Checkpoints"]
)


@router.get(
    "",
    response_model=list[CheckpointResponse]
)
def list_checkpoints(
    db: Session = Depends(get_db)
):

    service = CheckpointService(db)

    return service.list_active()


@router.get(
    "/{code}",
    response_model=CheckpointResponse,
    responses={
        404: {"description": "Checkpoint not found"},
        410: {"description": "Checkpoint inactive"},
        409: {"description": "Invalid indoor location"},
    }
)
def identify_checkpoint(
    code: str,
    db: Session = Depends(get_db)
):

    service = CheckpointService(db)

    try:
        return service.identify(code)

    except CheckpointNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except CheckpointInactiveError as error:
        raise HTTPException(
            status_code=410,
            detail=str(error)
        ) from error

    except InvalidCheckpointLocationError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error
