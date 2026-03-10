"""
SQLAlchemyClient - Database client using SQLAlchemy ORM.
"""

import logging
from typing import Any, List, Optional, Type, Dict

from test_framework.clients.base_client import BaseClient

logger = logging.getLogger(__name__)

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker, Session
    from sqlalchemy.engine import Engine
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    logger.warning("SQLAlchemy not installed. Install with: pip install sqlalchemy")


class SQLAlchemyClient(BaseClient):
    """
    SQLAlchemy database client.
    
    Features:
    - Connection pooling
    - ORM support
    - Raw SQL execution
    - Transaction management
    
    Usage:
        client = SQLAlchemyClient(
            connection_string="postgresql://user:pass@localhost/db"
        )
        
        # ORM query
        users = client.query(User).filter(User.active == True).all()
        
        # Raw SQL
        results = client.execute("SELECT * FROM users WHERE id = :id", {"id": 1})
        
        client.close()
    """
    
    def __init__(self, **settings):
        """
        Initialize database client.
        
        Args:
            connection_string (str): Database connection string
            pool_size (int): Connection pool size (default: 5)
            echo (bool): Echo SQL statements (default: False)
        """
        if not SQLALCHEMY_AVAILABLE:
            raise ImportError("SQLAlchemy is not installed")
        
        super().__init__(**settings)
        
        self.connection_string = settings.get('connection_string', settings.get('url', ''))
        self.pool_size = settings.get('pool_size', 5)
        self.echo = settings.get('echo', False)
        
        self._create_engine()
    
    def _create_engine(self) -> None:
        """Create SQLAlchemy engine and session."""
        self.engine: Engine = create_engine(
            self.connection_string,
            pool_size=self.pool_size,
            echo=self.echo
        )
        
        self.SessionLocal = sessionmaker(bind=self.engine)
        logger.info(f"Database connection established")
    
    def get_session(self) -> "Session":
        """Get a new database session."""
        return self.SessionLocal()
    
    def query(self, model: Type) -> Any:
        """
        Start a query for a model.
        
        Args:
            model: SQLAlchemy model class
        
        Returns:
            Query object
        """
        session = self.get_session()
        return session.query(model)
    
    def execute(self, sql: str, params: Optional[Dict] = None) -> List[Dict]:
        """
        Execute raw SQL.
        
        Args:
            sql: SQL query string
            params: Query parameters
        
        Returns:
            List of result dictionaries
        """
        with self.engine.connect() as conn:
            result = conn.execute(text(sql), params or {})
            if result.returns_rows:
                columns = result.keys()
                return [dict(zip(columns, row)) for row in result.fetchall()]
            return []
    
    def insert(self, obj: Any) -> Any:
        """Insert an object into database."""
        session = self.get_session()
        try:
            session.add(obj)
            session.commit()
            session.refresh(obj)
            return obj
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def update(self, obj: Any) -> Any:
        """Update an object in database."""
        session = self.get_session()
        try:
            session.merge(obj)
            session.commit()
            return obj
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def delete(self, obj: Any) -> None:
        """Delete an object from database."""
        session = self.get_session()
        try:
            session.delete(obj)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def close(self) -> None:
        """Close engine and all connections."""
        self.engine.dispose()
        logger.info("Database connection closed")
