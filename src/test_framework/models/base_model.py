"""
BaseModel - Foundation for data models with validation.
"""

import copy
import json
import logging
from typing import Any, Dict, List, Optional, Type

from pydantic import BaseModel as PydanticBaseModel, ConfigDict
from deepdiff import DeepDiff
from faker import Faker

logger = logging.getLogger(__name__)

# Shared Faker instance
faker = Faker()


class BaseModel(PydanticBaseModel):
    """
    Base model class with validation and comparison.
    
    Built on Pydantic for automatic validation.
    
    Features:
    - JSON schema validation
    - Deep comparison with DeepDiff
    - Faker integration for test data
    - JSON serialization
    
    Usage:
        class User(BaseModel):
            name: str
            email: str
            age: int = 0
        
        user = User(name="John", email="john@example.com")
        user_dict = user.to_dict()
        
        # Validation
        User.model_validate({"name": "Jane", "email": "jane@example.com"})
    """
    
    model_config = ConfigDict(
        extra='allow',
        validate_assignment=True,
    )
    
    @classmethod
    def get_faker(cls) -> Faker:
        """Get Faker instance for generating test data."""
        return faker
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        return self.model_dump()
    
    def to_json(self) -> str:
        """Convert model to JSON string."""
        return self.model_dump_json()
    
    def copy_with(self, **kwargs) -> "BaseModel":
        """Create a copy with updated fields."""
        return self.model_copy(update=kwargs)
    
    def equals(self, other: "BaseModel", exclude: Optional[List[str]] = None) -> bool:
        """
        Compare with another model using DeepDiff.
        
        Args:
            other: Model to compare with
            exclude: Fields to exclude from comparison
        
        Returns:
            True if models are equal
        """
        if not isinstance(other, self.__class__):
            return False
        
        exclude_paths = [f"root['{f}']" for f in (exclude or [])]
        diff = DeepDiff(
            self.to_dict(), 
            other.to_dict(),
            exclude_paths=exclude_paths
        )
        
        if diff:
            logger.debug(f"Models differ: {diff.pretty()}")
            return False
        return True
    
    def __eq__(self, other: Any) -> bool:
        """Equality comparison."""
        if not isinstance(other, self.__class__):
            return False
        return self.equals(other)


class APIResponseModel(BaseModel):
    """
    Base model for API responses.
    
    Usage:
        class UserResponse(APIResponseModel):
            id: int
            name: str
            email: str
        
        response = api_client.get("/users/1")
        user = UserResponse.from_response(response)
    """
    
    @classmethod
    def from_response(cls, response) -> "APIResponseModel":
        """
        Create model from API response.
        
        Args:
            response: requests.Response object
        
        Returns:
            Model instance
        """
        if hasattr(response, 'json'):
            data = response.json()
        else:
            data = response
        return cls.model_validate(data)
    
    @classmethod
    def from_list_response(cls, response) -> List["APIResponseModel"]:
        """Create list of models from API response."""
        if hasattr(response, 'json'):
            data = response.json()
        else:
            data = response
        return [cls.model_validate(item) for item in data]
