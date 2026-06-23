"""
Pydantic models shared across the API, RAG, and recommender layers.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Union
from enum import Enum
from datetime import datetime


class ProductCategory(str, Enum):
    DAQ_HARDWARE = "DAQ Hardware"
    SENSOR = "Sensor"
    DATA_LOGGER = "Data Logger"
    SOFTWARE = "Software"
    CONTROLLER = "Controller"
    ACCESSORY = "Accessory"


class DocumentType(str, Enum):
    PRODUCT_PAGE = "product_page"
    DATASHEET = "datasheet"
    MANUAL = "manual"
    KB_ARTICLE = "knowledge_base_article"
    WHITEPAPER = "whitepaper"
    APPLICATION_NOTE = "application_note"


class DocumentMetadata(BaseModel):
    source: str  # "NI" | "Endaq"
    snapshot_date: str
    document_type: DocumentType
    product_category: ProductCategory
    product_name: str
    url: str
    last_scraped: str


class RetrievedChunk(BaseModel):
    chunk_id: str
    text: str
    score: float
    metadata: DocumentMetadata


class QueryAnalysis(BaseModel):
    """Output of the query-rewriting step."""
    original_query: str
    technical_intent: str
    required_features: List[str]
    industry_domain: Optional[str] = None
    hardware_need: Optional[str] = None
    software_need: Optional[str] = None
    constraints: List[str] = Field(default_factory=list)


class ProductRecommendation(BaseModel):
    product_name: str
    category: ProductCategory
    image_url: str
    description: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    reasoning: str
    matched_features: List[str]
    documentation_links: List[str]


class ComparisonTable(BaseModel):
    features: List[str]
    products: Dict[str, Dict[str, str]]  # product_name -> {feature: value}


class RecommendationResponse(BaseModel):
    customer_requirement: str
    summary: str
    query_analysis: QueryAnalysis
    recommended_products: List[ProductRecommendation]
    alternative_products: List[ProductRecommendation]
    comparison_table: Optional[ComparisonTable] = None
    references: List[RetrievedChunk]
    snapshot_date: str
    latency_ms: float
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class AnalyticsSummary(BaseModel):
    queries_processed: int
    most_recommended_products: List[Dict[str, Union[str, int]]]
    top_domains: List[Dict[str, Union[str, int]]]
    average_retrieval_score: float
    average_latency_ms: float
