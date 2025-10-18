"""
Motivation API endpoints with comprehensive error handling and validation.
"""
from typing import List
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse

from ....schemas.motivation import (
    NameRequest,
    MotivationalResponse,
    MotivationRequest,
    ErrorResponse
)
from ....services.motivation_service import MotivationService
from ....core.exceptions import (
    BaseAPIException,
    ValidationError,
    RateLimitError,
    create_http_exception
)
from ....core.security import RateLimiter
from ....core.logging import get_logger

# Initialize router
router = APIRouter(prefix="/motivation", tags=["motivation"])

# Initialize services
motivation_service = MotivationService()
logger = get_logger(__name__)


def check_rate_limit(client_id: str = "default") -> bool:
    """Check if client is within rate limits."""
    if not RateLimiter.is_allowed(client_id):
        raise RateLimitError(
            message="Too many requests. Please try again later.",
            retry_after=300  # 5 minutes
        )
    return True


@router.post(
    "/motivate",
    response_model=MotivationalResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a motivational message",
    description="Generate a personalized motivational message for the provided name.",
    responses={
        200: {
            "description": "Motivational message generated successfully",
            "model": MotivationalResponse
        },
        422: {
            "description": "Validation error",
            "model": ErrorResponse
        },
        429: {
            "description": "Rate limit exceeded",
            "model": ErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse
        }
    }
)
async def get_motivation(
    request: NameRequest,
    rate_limit: bool = Depends(check_rate_limit)
) -> MotivationalResponse:
    """
    Generate a personalized motivational message.
    
    - **name**: The name to generate motivation for (1-100 characters)
    
    Returns a motivational message with metadata.
    """
    try:
        logger.info("Received motivation request", name=request.name)
        
        # Generate motivation
        result = motivation_service.generate_motivation(
            name=request.name,
            category="general",
            intensity=7  # High motivation
        )
        
        # Create response
        response = MotivationalResponse(
            message=result["message"],
            name=result["name"],
            timestamp=result["timestamp"],
            message_id=result["message_id"]
        )
        
        logger.info(
            "Generated motivational message successfully",
            message_id=result["message_id"],
            name=request.name
        )
        
        return response
        
    except ValidationError as e:
        logger.warning("Validation error in motivation request", error=str(e))
        raise create_http_exception(e)
    
    except BaseAPIException as e:
        logger.error("API error in motivation request", error=str(e))
        raise create_http_exception(e)
    
    except Exception as e:
        logger.error("Unexpected error in motivation request", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Internal server error",
                "message": "An unexpected error occurred while generating motivation"
            }
        )


@router.post(
    "/motivate/advanced",
    response_model=MotivationalResponse,
    status_code=status.HTTP_200_OK,
    summary="Get an advanced motivational message",
    description="Generate a personalized motivational message with custom parameters.",
    responses={
        200: {
            "description": "Advanced motivational message generated successfully",
            "model": MotivationalResponse
        },
        422: {
            "description": "Validation error",
            "model": ErrorResponse
        },
        429: {
            "description": "Rate limit exceeded",
            "model": ErrorResponse
        }
    }
)
async def get_advanced_motivation(
    request: MotivationRequest,
    rate_limit: bool = Depends(check_rate_limit)
) -> MotivationalResponse:
    """
    Generate an advanced personalized motivational message.
    
    - **name**: The name to generate motivation for
    - **category**: Optional motivation category (general, fitness, career, personal)
    - **intensity**: Optional intensity level (1-10)
    - **include_timestamp**: Whether to include timestamp in response
    - **include_message_id**: Whether to include message ID in response
    """
    try:
        logger.info(
            "Received advanced motivation request",
            name=request.name,
            category=request.category,
            intensity=request.intensity
        )
        
        # Generate motivation
        result = motivation_service.generate_motivation(
            name=request.name,
            category=request.category,
            intensity=request.intensity
        )
        
        # Create response
        response = MotivationalResponse(
            message=result["message"],
            name=result["name"],
            timestamp=result["timestamp"] if request.include_timestamp else None,
            message_id=result["message_id"] if request.include_message_id else None
        )
        
        logger.info(
            "Generated advanced motivational message successfully",
            message_id=result["message_id"],
            name=request.name,
            category=request.category
        )
        
        return response
        
    except ValidationError as e:
        logger.warning("Validation error in advanced motivation request", error=str(e))
        raise create_http_exception(e)
    
    except BaseAPIException as e:
        logger.error("API error in advanced motivation request", error=str(e))
        raise create_http_exception(e)
    
    except Exception as e:
        logger.error("Unexpected error in advanced motivation request", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Internal server error",
                "message": "An unexpected error occurred while generating motivation"
            }
        )


@router.get(
    "/categories",
    response_model=List[str],
    status_code=status.HTTP_200_OK,
    summary="Get available categories",
    description="Get list of available motivation categories."
)
async def get_categories() -> List[str]:
    """Get available motivation categories."""
    try:
        categories = motivation_service.get_available_categories()
        logger.info("Retrieved motivation categories", count=len(categories))
        return categories
    except Exception as e:
        logger.error("Error retrieving categories", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve categories"
        )


@router.get(
    "/random",
    status_code=status.HTTP_200_OK,
    summary="Get random quote",
    description="Get a random motivational quote."
)
async def get_random_quote(name: str) -> dict:
    """Get a random motivational quote for the given name."""
    try:
        if not name or not name.strip():
            raise ValidationError("Name is required")
        
        quote = motivation_service.get_random_quote(name.strip())
        
        logger.info("Generated random quote", name=name)
        
        return {
            "quote": quote,
            "name": name.strip().title()
        }
        
    except ValidationError as e:
        raise create_http_exception(e)
    
    except Exception as e:
        logger.error("Error generating random quote", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate random quote"
        )


@router.get(
    "/stats",
    status_code=status.HTTP_200_OK,
    summary="Get service statistics",
    description="Get statistics about the motivation service."
)
async def get_stats() -> dict:
    """Get motivation service statistics."""
    try:
        stats = motivation_service.get_category_stats()
        logger.info("Retrieved service statistics", stats=stats)
        return {
            "categories": stats,
            "total_phrases": sum(stats.values()),
            "service_version": "1.0.0"
        }
    except Exception as e:
        logger.error("Error retrieving statistics", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics"
        )
