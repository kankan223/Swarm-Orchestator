"""Comprehensive database and system health monitoring."""
import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.core.error_handling import ErrorHandler
from app.core.database_operations import DatabaseOperations, ConnectionMonitor

logger = logging.getLogger(__name__)


class SystemHealthMonitor:
    """Comprehensive system health monitoring."""
    
    def __init__(self):
        self.db_operations = DatabaseOperations()
        self.connection_monitor = ConnectionMonitor()
        self.health_cache = {}
        self.cache_ttl = 60  # Cache health status for 60 seconds
    
    async def get_overall_health(self, db: AsyncSession) -> Dict[str, Any]:
        """Get overall system health status."""
        # Check if cached result is still valid
        if self.health_cache.get("timestamp"):
            cache_age = (datetime.utcnow() - datetime.fromisoformat(self.health_cache["timestamp"])).seconds
            if cache_age < self.cache_ttl:
                return self.health_cache["status"]
        
        health_status = {
            "timestamp": datetime.utcnow().isoformat(),
            "status": "unknown",
            "services": {},
            "metrics": {},
            "issues": []
        }
        
        # Check database health
        try:
            db_health = await self.db_operations.check_database_integrity(db)
            health_status["services"]["database"] = {
                "status": db_health["overall_status"],
                "details": db_health["checks"],
                "last_check": db_health["timestamp"]
            }
            
            if db_health["overall_status"] != "healthy":
                health_status["issues"].extend(db_health["issues"])
            
        except Exception as e:
            health_status["services"]["database"] = {
                "status": "error",
                "error": str(e),
                "last_check": datetime.utcnow().isoformat()
            }
            health_status["issues"].append(f"Database health check failed: {str(e)}")
        
        # Check Redis health
        try:
            from app.core.redis import check_health as redis_health
            redis_status = "healthy" if redis_health() else "unhealthy"
            
            health_status["services"]["redis"] = {
                "status": redis_status,
                "last_check": datetime.utcnow().isoformat()
            }
            
            if redis_status == "unhealthy":
                health_status["issues"].append("Redis connection failed")
            
        except Exception as e:
            health_status["services"]["redis"] = {
                "status": "error",
                "error": str(e),
                "last_check": datetime.utcnow().isoformat()
            }
            health_status["issues"].append(f"Redis health check failed: {str(e)}")
        
        # Check ChromaDB health
        try:
            from app.core.chroma import chroma_manager
            chroma_status = "healthy" if chroma_manager.check_health() else "unhealthy"
            
            health_status["services"]["chromadb"] = {
                "status": chroma_status,
                "last_check": datetime.utcnow().isoformat()
            }
            
            if chroma_status == "unhealthy":
                health_status["issues"].append("ChromaDB connection failed")
            
        except Exception as e:
            health_status["services"]["chromadb"] = {
                "status": "error",
                "error": str(e),
                "last_check": datetime.utcnow().isoformat()
            }
            health_status["issues"].append(f"ChromaDB health check failed: {str(e)}")
        
        # System metrics
        health_status["metrics"] = {
            "uptime": "unknown",  # Would be tracked separately
            "memory_usage": "unknown",
            "cpu_usage": "unknown",
            "disk_usage": "unknown"
        }
        
        # Determine overall status
        if not health_status["issues"]:
            health_status["status"] = "healthy"
        elif len(health_status["issues"]) <= 2:
            health_status["status"] = "degraded"
        else:
            health_status["status"] = "unhealthy"
        
        # Cache the result
        self.health_cache = {
            "timestamp": health_status["timestamp"],
            "status": health_status
        }
        
        return health_status
    
    async def get_database_metrics(self, db: AsyncSession) -> Dict[str, Any]:
        """Get detailed database metrics."""
        try:
            metrics = {}
            
            # Table sizes
            tables = ["events", "participants", "sessions", "venues", "approvals", "agent_logs", "conflicts"]
            for table in tables:
                try:
                    result = await db.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    metrics[f"{table}_count"] = result.scalar()
                except Exception as e:
                    logger.error(f"Failed to get count for {table}: {str(e)}")
                    metrics[f"{table}_count"] = 0
            
            # Database size (approximate)
            try:
                result = await db.execute(text("""
                    SELECT pg_size_pretty(pg_database_size(current_database()))
                """))
                metrics["database_size"] = result.scalar()
            except Exception as e:
                logger.error(f"Failed to get database size: {str(e)}")
                metrics["database_size"] = "Unknown"
            
            # Connection pool metrics
            connection_metrics = await self.connection_monitor.monitor_connections(db)
            metrics.update(connection_metrics)
            
            # Index usage
            try:
                result = await db.execute(text("""
                    SELECT schemaname, tablename, indexname, idx_scan, idx_tup_read, idx_tup_fetch
                    FROM pg_indexes 
                    WHERE schemaname = 'public'
                    ORDER BY idx_scan DESC
                    LIMIT 10
                """))
                metrics["top_indexes"] = [
                    {
                        "schema": row[0],
                        "table": row[1],
                        "index": row[2],
                        "scans": row[3],
                        "tuples_read": row[4],
                        "tuples_fetched": row[5]
                    }
                    for row in result
                ]
            except Exception as e:
                logger.error(f"Failed to get index metrics: {str(e)}")
                metrics["top_indexes"] = []
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to get database metrics: {str(e)}")
            return {"error": str(e)}
    
    async def get_performance_metrics(self, db: AsyncSession) -> Dict[str, Any]:
        """Get performance metrics and recommendations."""
        try:
            metrics = {}
            recommendations = []
            
            # Slow queries (top 10)
            try:
                result = await db.execute(text("""
                    SELECT query, mean_exec_time, calls, total_exec_time
                    FROM pg_stat_statements
                    WHERE mean_exec_time > 100
                    ORDER BY mean_exec_time DESC
                    LIMIT 10
                """))
                metrics["slow_queries"] = [
                    {
                        "query": row[0],
                        "avg_time_ms": row[1],
                        "calls": row[2],
                        "total_time_ms": row[3]
                    }
                    for row in result
                ]
                
                # Add recommendations
                for query in metrics["slow_queries"]:
                    if query["avg_time_ms"] > 1000:  # > 1 second
                        recommendations.append(f"Optimize slow query: {query['query'][:50]}...")
                
            except Exception as e:
                logger.error(f"Failed to get slow queries: {str(e)}")
                metrics["slow_queries"] = []
            
            # Table bloat
            try:
                result = await db.execute(text("""
                    SELECT schemaname, tablename, 
                           pg_size_pretty(pg_total_relation_size(schemaname::tablename)) as size,
                           pg_total_relation_size(schemaname::tablename) - pg_indexes_size(schemaname::tablename) as data_size,
                           pg_total_relation_size(schemaname::tablename) as total_size
                    FROM pg_tables 
                    WHERE schemaname = 'public'
                """))
                
                bloated_tables = []
                for row in result:
                    if row[4]:  # data_size > 0
                        bloat_ratio = row[5] / row[4]
                        if bloat_ratio > 0.3:  # > 30% bloat
                            bloated_tables.append({
                                "table": row[1],
                                "size": row[3],
                                "data_size": row[4],
                                "bloat_ratio": round(bloat_ratio, 2)
                            })
                            recommendations.append(f"Consider VACUUM ANALYZE for table {row[1]}")
                
                metrics["bloated_tables"] = bloated_tables
                
            except Exception as e:
                logger.error(f"Failed to get table bloat metrics: {str(e)}")
                metrics["bloated_tables"] = []
            
            metrics["recommendations"] = recommendations
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to get performance metrics: {str(e)}")
            return {"error": str(e)}
    
    async def cleanup_old_data(self, db: AsyncSession, days: int = 30) -> Dict[str, Any]:
        """Clean up old data to maintain performance."""
        cleanup_results = {
            "timestamp": datetime.utcnow().isoformat(),
            "cleaned": {},
            "errors": [],
            "total_cleaned": 0
        }
        
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Clean old agent logs
            result = await db.execute(text("""
                DELETE FROM agent_logs 
                WHERE created_at < :cutoff_date
            """), {"cutoff_date": cutoff_date})
            
            cleanup_results["cleaned"]["agent_logs"] = result.rowcount
            cleanup_results["total_cleaned"] += result.rowcount
            
            # Clean old approvals (keep only active ones)
            result = await db.execute(text("""
                DELETE FROM approvals 
                WHERE status = 'rejected' AND created_at < :cutoff_date
            """), {"cutoff_date": cutoff_date})
            
            cleanup_results["cleaned"]["old_approvals"] = result.rowcount
            cleanup_results["total_cleaned"] += result.rowcount
            
            logger.info(f"Cleanup completed: {cleanup_results['total_cleaned']} records removed")
            
        except Exception as e:
            logger.error(f"Cleanup failed: {str(e)}")
            cleanup_results["errors"].append(str(e))
        
        return cleanup_results


class HealthCheckScheduler:
    """Schedule periodic health checks."""
    
    def __init__(self):
        self.monitor = SystemHealthMonitor()
        self.running = False
        self.task = None
    
    async def start_monitoring(self, db: AsyncSession, interval_minutes: int = 5):
        """Start periodic health monitoring."""
        if self.running:
            return
        
        self.running = True
        
        async def health_check_loop():
            while self.running:
                try:
                    health = await self.monitor.get_overall_health(db)
                    logger.info(f"Health check: {health['status']}")
                    
                    # Alert on degraded or unhealthy status
                    if health["status"] in ["degraded", "unhealthy"]:
                        logger.warning(f"System health alert: {health['status']} - Issues: {len(health['issues'])}")
                    
                    await asyncio.sleep(interval_minutes * 60)
                    
                except Exception as e:
                    logger.error(f"Health check loop error: {str(e)}")
                    await asyncio.sleep(interval_minutes * 60)
        
        self.task = asyncio.create_task(health_check_loop())
        logger.info(f"Started health monitoring with {interval_minutes} minute intervals")
    
    async def stop_monitoring(self):
        """Stop health monitoring."""
        self.running = False
        
        if self.task:
            self.task.cancel()
            logger.info("Health monitoring stopped")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current monitoring status."""
        return {
            "running": self.running,
            "task_created": self.task is not None,
            "monitoring_active": self.running
        }
