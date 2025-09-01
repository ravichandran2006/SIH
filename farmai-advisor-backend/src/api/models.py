# src/api/models.py
from pydantic import BaseModel, Field, validator
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from enum import Enum

# Response Models
class StatusResponse(BaseModel):
    status: str
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)

class ErrorResponse(BaseModel):
    error: str
    detail: str
    timestamp: datetime = Field(default_factory=datetime.now)
    request_id: Optional[str] = None

# Farmer Models
class FarmerLocation(BaseModel):
    coordinates: Dict[str, float]  # {"lat": 12.9716, "lon": 77.5946}
    state: str
    district: str
    village: Optional[str] = None
    nearest_market: Optional[str] = None

class FarmDetails(BaseModel):
    total_land_ha: float = Field(gt=0, description="Total farm land in hectares")
    primary_crop: str
    crops_grown: List[str] = []
    soil_type: str = "loamy"
    irrigation_method: str = "drip"
    farming_experience_years: int = Field(ge=0, le=80)
    expected_yield: float = Field(gt=0)
    planting_date: str  # ISO date string
    target_yield: float = Field(gt=0)
    farmer_category: str = "small"  # small, marginal, large
    
    @validator('planting_date')
    def validate_planting_date(cls, v):
        try:
            datetime.fromisoformat(v)
            return v
        except ValueError:
            raise ValueError('Planting date must be in ISO format (YYYY-MM-DD)')

class FarmerPreferences(BaseModel):
    notification_method: str = "sms"  # sms, whatsapp, app
    language: str = "english"
    notification_time: str = "08:00"  # HH:MM format
    advisory_frequency: str = "daily"  # daily, weekly, on_demand

class FarmerProfile(BaseModel):
    farmer_id: str = Field(description="Phone number or unique identifier")
    name: str
    location: FarmerLocation
    farm_details: FarmDetails
    preferences: FarmerPreferences
    historical_data: Dict[str, Any] = {}
    current_season: str = "kharif"
    profile_completeness: float = Field(ge=0.0, le=1.0, default=0.0)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)

class FarmerProfileCreate(BaseModel):
    name: str
    phone_number: str = Field(pattern=r'^\+?[1-9]\d{1,14}$', description="Valid phone number")
    location: FarmerLocation
    farm_details: FarmDetails
    preferences: Optional[FarmerPreferences] = FarmerPreferences()

class FarmerProfileUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[FarmerLocation] = None
    farm_details: Optional[FarmDetails] = None
    preferences: Optional[FarmerPreferences] = None

# Recommendation Models
class RecommendationPriority(str, Enum):
    URGENT = "URGENT"
    HIGH = "HIGH" 
    MEDIUM = "MEDIUM"
    INFO = "INFO"

class RecommendationRequest(BaseModel):
    farmer_id: str
    realtime_data: Dict[str, Any]
    specific_domain: Optional[str] = None  # Focus on specific domain
    processing_mode: str = "production"    # production, development, safety_only
    force_triggers: List[str] = []         # Force specific triggers for testing

class RecommendationResponse(BaseModel):
    recommendation_id: str
    farmer_id: str
    domain: str
    priority: RecommendationPriority
    title: str
    detailed_guidance: Dict[str, Any]
    confidence: float = Field(ge=0.0, le=1.0)
    estimated_impact: str  # HIGH, MEDIUM, LOW
    implementation_timeline: Dict[str, Any]
    cost_estimate: Dict[str, Any]
    success_metrics: List[str]
    generated_at: datetime
    expires_at: Optional[datetime] = None
    
    # Intelligence metadata
    intelligence_metadata: Dict[str, Any] = {}
    safety_score: float = Field(ge=0.0, le=1.0)
    reasoning_path: List[str] = []
    grounding_sources: List[str] = []

class RecommendationBatch(BaseModel):
    farmer_id: str
    total_recommendations: int
    recommendations: List[RecommendationResponse]
    processing_summary: Dict[str, Any]
    generated_at: datetime = Field(default_factory=datetime.now)

# Feedback Models
class FeedbackAction(str, Enum):
    ACCEPTED = "accepted"
    MODIFIED = "modified" 
    REJECTED = "rejected"
    IGNORED = "ignored"

class FeedbackSubmission(BaseModel):
    recommendation_id: str
    farmer_id: str
    feedback_action: FeedbackAction
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating from 1-5")
    notes: Optional[str] = ""
    implementation_details: Optional[Dict[str, Any]] = {}

class FeedbackResponse(BaseModel):
    feedback_id: str
    recommendation_id: str
    farmer_id: str
    feedback_action: FeedbackAction
    rating: Optional[int]
    notes: str
    submitted_at: datetime
    processed: bool = False

# Analytics Models  
class AnalyticsTimeRange(str, Enum):
    LAST_7_DAYS = "last_7_days"
    LAST_30_DAYS = "last_30_days"
    LAST_90_DAYS = "last_90_days"
    CURRENT_SEASON = "current_season"

class FarmerAnalyticsRequest(BaseModel):
    farmer_id: str
    time_range: AnalyticsTimeRange = AnalyticsTimeRange.LAST_30_DAYS
    include_recommendations: bool = True
    include_feedback: bool = True
    include_financial: bool = True

class SystemAnalyticsRequest(BaseModel):
    time_range: AnalyticsTimeRange = AnalyticsTimeRange.LAST_30_DAYS
    include_performance: bool = True
    include_usage: bool = True
    include_safety: bool = True

# Notification Models
class NotificationChannel(str, Enum):
    SMS = "sms"
    WHATSAPP = "whatsapp"
    APP = "app"
    EMAIL = "email"

class NotificationRequest(BaseModel):
    farmer_id: str
    message: str
    channel: NotificationChannel
    priority: str = "MEDIUM"
    language: Optional[str] = "english"
    scheduled_time: Optional[datetime] = None

class NotificationResponse(BaseModel):
    notification_id: str
    farmer_id: str
    channel: NotificationChannel
    status: str  # sent, delivered, failed, pending
    sent_at: datetime
    delivered_at: Optional[datetime] = None

# Government Schemes Models
class SchemeEligibilityRequest(BaseModel):
    farmer_id: str
    check_all_schemes: bool = True
    specific_schemes: List[str] = []
    include_application_guidance: bool = True

class SchemeApplication(BaseModel):
    scheme_name: str
    farmer_id: str
    application_data: Dict[str, Any]
    documents_uploaded: List[str] = []

# Health Check Models
class SystemHealthResponse(BaseModel):
    overall_status: str
    components: Dict[str, Dict[str, Any]]
    performance_metrics: Dict[str, Any]
    last_check: datetime = Field(default_factory=datetime.now)

# Authentication Models
class UserLogin(BaseModel):
    phone_number: str = Field(pattern=r'^\+?[1-9]\d{1,14}$')
    password: Optional[str] = None
    otp_request: bool = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    farmer_id: str

class OTPRequest(BaseModel):
    phone_number: str = Field(pattern=r'^\+?[1-9]\d{1,14}$')

class OTPVerification(BaseModel):
    phone_number: str
    otp: str = Field(pattern=r'^\d{6}$')
