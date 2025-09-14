# backend/utils/aws_client.py
from functools import lru_cache
from typing import Optional

import boto3
from botocore.config import Config as BotoConfig

from .config import settings
from .logger import get_logger

_logger = get_logger("aws_client")


@lru_cache(maxsize=1)
def _boto_session() -> boto3.session.Session:
    """Create and cache a boto3 Session using settings/env credentials.
    Cached to reuse connections across calls.
    """
    kwargs = {
        "region_name": settings.aws_region,
    }

    # Only pass explicit credentials if provided (env/instance role still works otherwise)
    access_key: Optional[str] = settings.aws_access_key_id or None
    secret_key: Optional[str] = settings.aws_secret_access_key or None

    if access_key and secret_key:
        _logger.info(f"Using AWS credentials: {access_key[:8]}... for region {settings.aws_region}")
        kwargs.update(
            {
                "aws_access_key_id": access_key,
                "aws_secret_access_key": secret_key,
            }
        )
        _logger.info("Using explicit AWS credentials from settings for session creation")
    else:
        _logger.info("Using default AWS credential provider chain for session creation")

    return boto3.session.Session(**kwargs)


@lru_cache(maxsize=64)
def get_aws_client(service_name: str):
    """Return a boto3 client for the given service with sane defaults.

    Cached per service to avoid recreating clients repeatedly.
    """
    _logger.info(f"Creating boto3 client for service '{service_name}' in region '{settings.aws_region}'")

    session = _boto_session()
    config = BotoConfig(
        retries={"max_attempts": 10, "mode": "standard"},
        user_agent_extra=f"cloud-monitor/{settings.version}",
    )
    return session.client(service_name, config=config)


@lru_cache(maxsize=64)
def get_aws_resource(service_name: str):
    """Return a boto3 resource for the given service.

    Cached per service to avoid recreating resources repeatedly.
    """
    _logger.info(f"Creating boto3 resource for service '{service_name}' in region '{settings.aws_region}'")

    session = _boto_session()
    config = BotoConfig(
        retries={"max_attempts": 10, "mode": "standard"},
        user_agent_extra=f"cloud-monitor/{settings.version}",
    )
    return session.resource(service_name, config=config)

