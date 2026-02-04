from pydantic import BaseModel
from typing import Dict, List


class RateStatistic(BaseModel):
    """Estadística basada en ratio"""
    percentage: float
    killed: int
    total: int


class StatisticsResponse(BaseModel):
    """Response del endpoint calculateStatistics"""
    
    # Mutation Score global
    mutation_score: RateStatistic
    
    # Kill rate por test (test_id -> estadística)
    kill_rate_per_test: Dict[str, RateStatistic]
    
    # Kill rate por mutante (mutant_id -> estadística)
    kill_rate_per_mutant: Dict[str, RateStatistic]
    
    # Mutantes casi nunca muertos
    rarely_killed_mutants: List[str]
    
    # Mutantes subsumidos
    subsumed_mutants: List[str]
    
    # Tests que matan mutantes únicos
    tests_with_unique_kills: Dict[str, List[str]]


class AnalysisResponse(BaseModel):
    """Response del endpoint uploadResults"""
    conversation_id: str
    analysis: str


class ChatRequest(BaseModel):
    """Request para el endpoint chatQuestion"""
    conversation_id: str
    question: str


class ChatResponse(BaseModel):
    """Response del endpoint chatQuestion"""
    response: str


class ErrorResponse(BaseModel):
    """Response de error"""
    error: str
