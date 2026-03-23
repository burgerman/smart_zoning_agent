from typing import List, Dict, Optional
from pydantic import BaseModel, Field


# --- Data Schemas ---

class ZoningRule(BaseModel):
    policy_type: str = Field(description="One of: 'lot_size', 'building_height', 'parking_mandates', 'dwelling_restrictions', 'permitted_housing', 'setbacks', 'density_regulations'")
    geographic_area: str = Field(description="The specific zone name, e.g., 'R-1 Residential'")
    housing_restriction: str = Field(description="e.g., 'Single-Family Only', 'ADUs Permitted'")
    metric_value: str = Field(description="The actual requirement, e.g., 'Maximum 35 feet'")
    source_context_quote: str = Field(description="Verbatim quote from the PDF for RAG grounding")

class MunicipalityDocumentExtract(BaseModel):
    municipality_name: str
    province: str
    county_or_region: str
    rules: List[ZoningRule]

# --- Search & Query Schemas ---

class QueryFilters(BaseModel):
    municipality: Optional[str] = Field(default=None, description="Name of the city/town/township/village, e.g. City of Waterloo, City of Toronto.")
    province: Optional[str] = Field(default=None, description="The Canadian province or territory, e.g., 'Ontario', 'British Columbia'. Defaults to 'Ontario' for MVP.")
    policy_type: Optional[str] = Field(default=None, description="One of: 'lot_size', 'building_height', 'parking_mandates', 'dwelling_restrictions', 'permitted_housing', 'setbacks', 'density_regulations'")
    geographic_area: Optional[str] = Field(default=None, description="Specific zone or neighborhood mentioned, e.g. downtown, uptown, residential, commercial")
    housing_restriction: Optional[str] = Field(default=None, description="e.g., 'Single-Family', 'ADU', 'Multi-Family'")
    is_general_question: bool = Field(default=False, description="True if the user is asking a broad question without specific filters.")

class QueryRequest(BaseModel):
    query: str = Field(..., description="The natural language question from the user regarding zoning laws.", min_length=3)

class Source(BaseModel):
    municipality: str
    source_url: str
    quote: str

class ZoningResponse(BaseModel):
    answer: str = Field(description="The natural language answer based on the provided context.")
    sources: List[Source] = Field(description="List of specific rules/sources used to support the answer.")