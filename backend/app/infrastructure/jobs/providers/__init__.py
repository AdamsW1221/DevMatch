"""
DevMatch — Jobs Providers Package
"""
from app.infrastructure.jobs.providers.arbeitnow import ArbeitnowProvider
from app.infrastructure.jobs.providers.hackernews import HackerNewsProvider
from app.infrastructure.jobs.providers.himalayas import HimalayasProvider
from app.infrastructure.jobs.providers.jobicy import JobicyProvider
from app.infrastructure.jobs.providers.jobspy_provider import JobSpyProvider
from app.infrastructure.jobs.providers.jsearch import JSearchProvider
from app.infrastructure.jobs.providers.linkedin import LinkedInProvider
from app.infrastructure.jobs.providers.remoteok import RemoteOKProvider
from app.infrastructure.jobs.providers.remotive import RemotiveProvider

__all__ = [
    "RemoteOKProvider",
    "RemotiveProvider",
    "ArbeitnowProvider",
    "JobicyProvider",
    "HimalayasProvider",
    "HackerNewsProvider",
    "JobSpyProvider",
    "JSearchProvider",
    "LinkedInProvider",
]
