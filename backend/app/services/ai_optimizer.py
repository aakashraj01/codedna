"""
AI-Powered Optimization Service
Uses Ollama LLM for intelligent optimization suggestions
"""

import structlog
from typing import Dict, List, Optional
import ollama

from app.core.config import settings
from app.core.genetic.chromosome import BackendConfiguration

logger = structlog.get_logger()


class AIOptimizer:
    """
    AI-powered optimization advisor using local LLM (Ollama)
    
    Features:
    - SQL query optimization suggestions
    - Configuration recommendations
    - Root cause analysis
    - Natural language explanations
    """
    
    def __init__(self):
        self.client = ollama.Client(host=settings.OLLAMA_URL)
        self.model = settings.OLLAMA_MODEL
        
        logger.info(
            "AIOptimizer initialized",
            ollama_url=settings.OLLAMA_URL,
            model=self.model
        )
    
    def optimize_sql_query(self, query: str, schema: Optional[str] = None) -> Dict:
        """
        Analyze SQL query and suggest optimizations
        
        Args:
            query: SQL query to optimize
            schema: Optional database schema
            
        Returns:
            Dict with optimized query and explanations
        """
        
        prompt = f"""You are a database optimization expert. Analyze this SQL query and suggest optimizations.

Original Query:
```sql
{query}
```

{f"Database Schema: {schema}" if schema else ""}

Provide:
1. Optimized query
2. Explanation of changes
3. Index recommendations
4. Estimated performance improvement

Format your response as JSON with keys: optimized_query, explanation, index_recommendations, estimated_improvement
"""
        
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                stream=False
            )
            
            # Parse response
            result_text = response.get('response', '')
            
            logger.info(
                "SQL optimization suggested",
                original_length=len(query),
                response_length=len(result_text)
            )
            
            return {
                "original_query": query,
                "ai_analysis": result_text,
                "model": self.model
            }
        
        except Exception as e:
            logger.error("SQL optimization failed", error=str(e), exc_info=e)
            return {
                "original_query": query,
                "ai_analysis": f"AI analysis unavailable: {str(e)}",
                "model": self.model
            }
    
    def suggest_configuration(
        self, 
        current_config: BackendConfiguration,
        performance_issues: List[str]
    ) -> Dict:
        """
        Suggest configuration improvements based on performance issues
        
        Args:
            current_config: Current backend configuration
            performance_issues: List of observed issues
            
        Returns:
            AI suggestions for configuration improvements
        """
        
        prompt = f"""You are a backend performance expert. Given the current configuration and performance issues, suggest improvements.

Current Configuration:
- Thread Pool Size: {current_config.thread_pool_size}
- DB Connection Pool: {current_config.db_connection_pool_size}
- Cache Strategy: {current_config.cache_strategy}
- Cache TTL: {current_config.cache_ttl_seconds}s
- API Rate Limit: {current_config.api_rate_limit_per_minute}/min

Performance Issues:
{chr(10).join(f"- {issue}" for issue in performance_issues)}

Suggest specific parameter changes and explain why. Be concise and technical.
"""
        
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                stream=False
            )
            
            result_text = response.get('response', '')
            
            logger.info("Configuration suggestions generated")
            
            return {
                "current_config": current_config.to_dict(),
                "issues": performance_issues,
                "ai_suggestions": result_text,
                "model": self.model
            }
        
        except Exception as e:
            logger.error("Configuration suggestion failed", error=str(e))
            return {
                "current_config": current_config.to_dict(),
                "issues": performance_issues,
                "ai_suggestions": f"AI suggestions unavailable: {str(e)}",
                "model": self.model
            }
    
    def explain_optimization(
        self, 
        before_config: BackendConfiguration,
        after_config: BackendConfiguration,
        fitness_improvement: float
    ) -> str:
        """
        Generate natural language explanation of optimization
        
        Args:
            before_config: Original configuration
            after_config: Optimized configuration
            fitness_improvement: Fitness improvement percentage
            
        Returns:
            Natural language explanation
        """
        
        prompt = f"""You are explaining a backend optimization to a developer. 

The genetic algorithm evolved the configuration:

BEFORE:
- Thread Pool: {before_config.thread_pool_size}
- DB Pool: {before_config.db_connection_pool_size}  
- Cache: {before_config.cache_strategy}, TTL: {before_config.cache_ttl_seconds}s

AFTER:
- Thread Pool: {after_config.thread_pool_size}
- DB Pool: {after_config.db_connection_pool_size}
- Cache: {after_config.cache_strategy}, TTL: {after_config.cache_ttl_seconds}s

Fitness improved by {fitness_improvement:.1f}%

Explain in 2-3 sentences why these changes improved performance. Be conversational and insightful.
"""
        
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                stream=False
            )
            
            explanation = response.get('response', '').strip()
            
            logger.info("Optimization explanation generated")
            
            return explanation
        
        except Exception as e:
            logger.error("Explanation generation failed", error=str(e))
            return f"The optimization improved fitness by {fitness_improvement:.1f}% through configuration evolution."
    
    def analyze_bottleneck(self, metrics: Dict) -> Dict:
        """
        Analyze performance metrics and identify bottlenecks
        
        Args:
            metrics: Performance metrics dict
            
        Returns:
            AI analysis of bottlenecks
        """
        
        prompt = f"""You are a performance analysis expert. Analyze these metrics and identify bottlenecks.

Metrics:
- Latency P95: {metrics.get('latency_p95', 0)}ms
- Requests/sec: {metrics.get('requests_per_second', 0)}
- Error Rate: {metrics.get('error_rate', 0):.3%}
- CPU Usage: {metrics.get('cpu_usage', 0):.1%}
- Memory Usage: {metrics.get('memory_usage', 0):.1%}

Identify the TOP 3 bottlenecks and suggest specific solutions. Be concise.
"""
        
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                stream=False
            )
            
            analysis = response.get('response', '').strip()
            
            logger.info("Bottleneck analysis completed")
            
            return {
                "metrics": metrics,
                "ai_analysis": analysis,
                "model": self.model
            }
        
        except Exception as e:
            logger.error("Bottleneck analysis failed", error=str(e))
            return {
                "metrics": metrics,
                "ai_analysis": f"Analysis unavailable: {str(e)}",
                "model": self.model
            }

