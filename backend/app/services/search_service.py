"""
SearXNG Search Service with Trusted Domain Filtering.

Provides web search capabilities with source credibility scoring
for legal and compliance queries.
"""

from typing import List, Optional, Tuple, Literal
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel

from app.config import settings


# =====================================================
# Trusted Domains for India
# Government sources get highest priority
# =====================================================

TRUSTED_DOMAINS_INDIA = {
    # Central Government (Trust Score: 1.0)
    "government": [
        ".gov.in",
        "mca.gov.in",          # Ministry of Corporate Affairs
        "incometax.gov.in",    # Income Tax
        "gst.gov.in",          # GST Portal
        "startupindia.gov.in", # Startup India
        "msme.gov.in",         # MSME
        "labour.gov.in",       # Ministry of Labour
        "fssai.gov.in",        # Food Safety
        "rbi.org.in",          # RBI
        "sebi.gov.in",         # SEBI
        "epfindia.gov.in",     # EPFO
        "esic.in",             # ESIC
        "dgft.gov.in",         # DGFT
        "cbic.gov.in",         # CBIC
        "pib.gov.in",          # Press Information Bureau
    ],
    # Professional Bodies (Trust Score: 0.9)
    "professional_body": [
        "icai.org",            # Institute of Chartered Accountants
        "icsi.edu",            # Company Secretaries
        "icmai.in",            # Cost Accountants
        "barcouncilofindia.org",
        "icaionline.org",
    ],
    # Authoritative News/Info (Trust Score: 0.7)
    "news": [
        "economictimes.com",
        "livemint.com",
        "moneycontrol.com",
        "business-standard.com",
        "financialexpress.com",
    ],
}


class SearchResult(BaseModel):
    """
    Enhanced search result with source credibility.
    
    Includes trust scoring and source type for citation building.
    """
    
    title: str
    url: str
    content: str
    engine: str
    is_trusted: bool = False
    trust_score: float = 0.0
    source_type: Literal["government", "professional_body", "news", "other"] = "other"

    def to_citation(self) -> str:
        """
        Generate a citation string for use in agent prompts.
        
        Example: "According to MCA guidelines (mca.gov.in)..."
        """
        domain = urlparse(self.url).netloc.replace("www.", "")
        
        if self.source_type == "government":
            return f"According to official government source ({domain})"
        elif self.source_type == "professional_body":
            return f"As per {domain}"
        else:
            return f"Source: {domain}"


class SearchService:
    """
    SearXNG integration for web search with trusted domain filtering.
    
    Features:
    - Source credibility scoring
    - Priority sorting for government sources
    - Specialized methods for compliance/legal queries
    - Citation-ready output
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        trusted_domains: Optional[dict] = None,
    ):
        self.base_url = base_url or settings.SEARXNG_URL
        self.trusted_domains = trusted_domains or TRUSTED_DOMAINS_INDIA

    def _calculate_trust_score(
        self, url: str
    ) -> Tuple[bool, float, Literal["government", "professional_body", "news", "other"]]:
        """
        Calculate trust score for a URL based on domain.
        
        Returns: (is_trusted, trust_score, source_type)
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()

            # Check government domains
            for trusted in self.trusted_domains.get("government", []):
                if domain.endswith(trusted) or trusted in domain:
                    return True, 1.0, "government"

            # Check professional bodies
            for trusted in self.trusted_domains.get("professional_body", []):
                if domain.endswith(trusted) or trusted in domain:
                    return True, 0.9, "professional_body"

            # Check trusted news
            for trusted in self.trusted_domains.get("news", []):
                if domain.endswith(trusted) or trusted in domain:
                    return True, 0.7, "news"

            return False, 0.0, "other"
        except Exception:
            return False, 0.0, "other"

    async def search(
        self,
        query: str,
        categories: Optional[List[str]] = None,
        language: str = "en",
        num_results: int = 10,
        prioritize_trusted: bool = False,
    ) -> List[SearchResult]:
        """Perform a web search using SearXNG."""
        params = {
            "q": query,
            "format": "json",
            "language": language,
        }

        if categories:
            params["categories"] = ",".join(categories)

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/search",
                    params=params,
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()
            except Exception:
                # Return empty results on error
                return []

        results = []
        for item in data.get("results", []):
            url = item.get("url", "")
            is_trusted, trust_score, source_type = self._calculate_trust_score(url)

            results.append(
                SearchResult(
                    title=item.get("title", ""),
                    url=url,
                    content=item.get("content", ""),
                    engine=item.get("engine", ""),
                    is_trusted=is_trusted,
                    trust_score=trust_score,
                    source_type=source_type,
                )
            )

        # Sort by trust score if prioritizing trusted sources
        if prioritize_trusted:
            results.sort(key=lambda x: (-x.trust_score, x.title))

        return results[:num_results]

    async def search_india_specific(
        self,
        query: str,
        category: str = "general",
        prioritize_government: bool = True,
    ) -> List[SearchResult]:
        """Search with India-specific context, prioritizing official sources."""
        india_query = f"{query} India"
        return await self.search(
            query=india_query,
            categories=[category],
            language="en",
            prioritize_trusted=prioritize_government,
        )

    async def search_compliance(
        self,
        query: str,
        num_results: int = 10,
    ) -> List[SearchResult]:
        """
        Search specifically for compliance/regulatory information.
        Always prioritizes government sources.
        """
        compliance_query = f"{query} India regulation compliance official"
        results = await self.search(
            query=compliance_query,
            categories=["general"],
            language="en",
            num_results=num_results * 2,  # Get more, then filter
            prioritize_trusted=True,
        )

        # For compliance, prefer trusted sources
        trusted = [r for r in results if r.is_trusted]
        if len(trusted) >= num_results // 2:
            return trusted[:num_results]

        return results[:num_results]

    async def search_legal(
        self,
        query: str,
        num_results: int = 10,
    ) -> List[SearchResult]:
        """
        Search for legal/registration information.
        Prioritizes MCA, government portals.
        """
        legal_query = f"{query} India official registration"
        return await self.search(
            query=legal_query,
            categories=["general"],
            language="en",
            num_results=num_results,
            prioritize_trusted=True,
        )

    def build_citations_prompt(self, results: List[SearchResult]) -> str:
        """
        Build a citations section for agent prompts.
        
        This forces the agent to reference specific sources
        in its response, improving credibility.
        """
        if not results:
            return ""

        trusted_results = [r for r in results if r.is_trusted]

        if not trusted_results:
            return ""

        citations = ["### Verified Sources (MUST reference these):"]
        for i, result in enumerate(trusted_results[:5], 1):
            citations.append(
                f"\n[{i}] {result.title}\n"
                f"    Source: {result.source_type.replace('_', ' ').title()}\n"
                f"    URL: {result.url}\n"
                f"    Context: {result.content[:200]}..."
            )

        citations.append(
            "\n**IMPORTANT**: When providing information from these sources, "
            "cite them as: 'According to [Source Name]...' or 'As per [Source Name]...'"
        )

        return "\n".join(citations)


# Singleton instance
_search_service: Optional[SearchService] = None


def get_search_service() -> SearchService:
    """Get the singleton search service instance."""
    global _search_service
    if _search_service is None:
        _search_service = SearchService()
    return _search_service
