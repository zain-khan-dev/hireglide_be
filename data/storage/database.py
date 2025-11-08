import asyncio
import logging
from typing import Any, Dict, List, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
import asyncpg
import aioredis
from contextlib import asynccontextmanager

from config.settings import Settings
from core.models.job import Job, Base as JobBase
from core.models.location import Location, Base as LocationBase


class DatabaseConnection:
    """
    Database connection manager for handling database operations.
    Supports both PostgreSQL (for job listings) and Redis (for caching).
    """
    
    def __init__(self):
        self.settings = Settings()
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Database engines
        self.async_engine = None
        self.sync_engine = None
        self.async_session = None
        self.redis_client = None
        
        # Connection parameters
        self.database_url = self.settings.DATABASE_URL
        self.redis_url = self.settings.REDIS_URL
        
    async def connect(self):
        """
        Establish connections to database and Redis cache.
        """
        self.logger.info("Connecting to database...")
        
        try:
            # Create async engine for PostgreSQL
            self.async_engine = create_async_engine(
                self.database_url,
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                echo=False  # Set to True for SQL query logging
            )
            
            # Create sync engine for compatibility
            self.sync_engine = create_engine(
                self.database_url,
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                echo=False
            )
            
            # Create async session factory
            self.async_session = sessionmaker(
                self.async_engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Initialize Redis client
            if self.redis_url:
                self.redis_client = await aioredis.from_url(
                    self.redis_url,
                    encoding="utf-8",
                    decode_responses=True
                )
            
            self.logger.info("Database connections established successfully")
            
            # Create tables if they don't exist
            await self.create_tables()
            
        except Exception as e:
            self.logger.error(f"Error connecting to database: {str(e)}")
            raise
    
    async def create_tables(self):
        """
        Create database tables if they don't exist.
        """
        self.logger.info("Creating database tables...")
        
        async with self.async_engine.begin() as conn:
            # Create all tables defined in models
            await conn.run_sync(JobBase.metadata.create_all)
            await conn.run_sync(LocationBase.metadata.create_all)
        
        self.logger.info("Database tables created successfully")
    
    async def disconnect(self):
        """
        Close database connections.
        """
        self.logger.info("Disconnecting from database...")
        
        if self.async_engine:
            await self.async_engine.dispose()
        
        if self.redis_client:
            await self.redis_client.close()
        
        self.logger.info("Database connections closed")
    
    @asynccontextmanager
    async def get_session(self):
        """
        Context manager for database sessions.
        """
        async with self.async_session() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def execute(self, query: str, *args) -> Any:
        """
        Execute a raw SQL query.
        
        Args:
            query (str): SQL query to execute
            *args: Query parameters
            
        Returns:
            Any: Query result
        """
        async with self.get_session() as session:
            result = await session.execute(text(query), args)
            await session.commit()
            return result
    
    async def fetch_one(self, query: str, *args) -> Optional[Dict]:
        """
        Fetch a single record from the database.
        
        Args:
            query (str): SQL query to execute
            *args: Query parameters
            
        Returns:
            Optional[Dict]: Single record or None
        """
        async with self.get_session() as session:
            result = await session.execute(text(query), args)
            row = result.fetchone()
            if row:
                return dict(row._mapping)
            return None
    
    async def fetch_all(self, query: str, *args) -> List[Dict]:
        """
        Fetch all records from the database.
        
        Args:
            query (str): SQL query to execute
            *args: Query parameters
            
        Returns:
            List[Dict]: List of records
        """
        async with self.get_session() as session:
            result = await session.execute(text(query), args)
            rows = result.fetchall()
            return [dict(row._mapping) for row in rows]
    
    async def upsert_job(self, job_data: Dict) -> bool:
        """
        Upsert a job record - insert if new, update if exists.
        
        Args:
            job_data (Dict): Job data to upsert
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Check if job exists
            query = "SELECT job_id FROM job_listings WHERE job_id = $1"
            existing_job = await self.fetch_one(query, job_data["job_id"])
            
            if existing_job:
                # Update existing record
                update_query = """
                    UPDATE job_listings 
                    SET title = $1, company_name = $2, compensation = $3, 
                        description = $4, job_location = $5, last_updated_at = NOW()
                    WHERE job_id = $6
                """
                await self.execute(update_query, 
                    job_data.get("title"), 
                    job_data.get("company_name"), 
                    job_data.get("compensation"),
                    job_data.get("description"), 
                    job_data.get("job_location"), 
                    job_data["job_id"]
                )
            else:
                # Insert new record
                insert_query = """
                    INSERT INTO job_listings 
                    (job_id, title, company_name, compensation, description, job_location, first_seen_at, last_updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, NOW(), NOW())
                """
                await self.execute(insert_query, 
                    job_data["job_id"], 
                    job_data.get("title"), 
                    job_data.get("company_name"), 
                    job_data.get("compensation"),
                    job_data.get("description"), 
                    job_data.get("job_location")
                )
            
            return True
        except Exception as e:
            self.logger.error(f"Error upserting job: {str(e)}")
            return False
    
    async def get_jobs_by_location(self, location: str, limit: int = 100) -> List[Dict]:
        """
        Get jobs for a specific location.
        
        Args:
            location (str): Location to filter by
            limit (int): Maximum number of jobs to return
            
        Returns:
            List[Dict]: List of job records
        """
        query = """
            SELECT * FROM job_listings 
            WHERE job_location = $1 
            ORDER BY last_updated_at DESC 
            LIMIT $2
        """
        return await self.fetch_all(query, location, limit)
    
    async def get_recent_jobs(self, days: int = 7, limit: int = 100) -> List[Dict]:
        """
        Get recently updated jobs.
        
        Args:
            days (int): Number of days to look back
            limit (int): Maximum number of jobs to return
            
        Returns:
            List[Dict]: List of job records
        """
        query = """
            SELECT * FROM job_listings 
            WHERE last_updated_at >= NOW() - INTERVAL '$1 days'
            ORDER BY last_updated_at DESC 
            LIMIT $2
        """
        return await self.fetch_all(query, days, limit)
    
    async def delete_old_records(self, days: int = 21) -> int:
        """
        Delete records older than specified days to enforce retention policy.
        
        Args:
            days (int): Number of days to retain records
            
        Returns:
            int: Number of deleted records
        """
        query = """
            DELETE FROM job_listings
            WHERE first_seen_at < NOW() - INTERVAL '$1 days'
        """
        result = await self.execute(query, days)
        return result.rowcount if result else 0
    
    async def cache_get(self, key: str) -> Optional[str]:
        """
        Get a value from Redis cache.
        
        Args:
            key (str): Cache key
            
        Returns:
            Optional[str]: Cached value or None
        """
        if self.redis_client:
            try:
                return await self.redis_client.get(key)
            except Exception as e:
                self.logger.warning(f"Error getting from cache: {str(e)}")
        return None
    
    async def cache_set(self, key: str, value: str, expire: int = 3600) -> bool:
        """
        Set a value in Redis cache.
        
        Args:
            key (str): Cache key
            value (str): Value to cache
            expire (int): Expiration time in seconds
            
        Returns:
            bool: True if successful, False otherwise
        """
        if self.redis_client:
            try:
                await self.redis_client.set(key, value, ex=expire)
                return True
            except Exception as e:
                self.logger.warning(f"Error setting cache: {str(e)}")
        return False
    
    async def cache_delete(self, key: str) -> bool:
        """
        Delete a key from Redis cache.
        
        Args:
            key (str): Cache key to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        if self.redis_client:
            try:
                result = await self.redis_client.delete(key)
                return result > 0
            except Exception as e:
                self.logger.warning(f"Error deleting from cache: {str(e)}")
        return False
