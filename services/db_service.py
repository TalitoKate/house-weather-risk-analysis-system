from mongoengine import Document, Q
from mongoengine.fields import ReferenceField
from typing import Type, Dict, Any, Optional, List, Union
import uuid
from bson import ObjectId

class DatabaseService:
    """Base service for database CRUD operations"""

    def __init__(self, model: Type[Document]):
        self.model = model

    def _parse_pk(self, raw_id: str):

        cleaned = raw_id.strip('"\'')              

        try:
            return uuid.UUID(cleaned)
        except ValueError:
            pass
        try:
            return ObjectId(cleaned)
        except Exception:
            raise ValueError(f"bad id format: {raw_id}")  

    def get_all(
        self,
        page: int = 1,
        page_size: int = 10,
        sort: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Get all documents with pagination, sorting and filtering"""
        skip = (page - 1) * page_size

        query = self.model.objects  

        if filters:
            filter_q = self._build_query_from_filters(filters)
            if filter_q:
                query = query.filter(filter_q)

        if sort:

            query = query.order_by(sort)  

        total = query.count()


        items = query.skip(skip).limit(page_size)

        return {
            "items": list(items),
            "page": page,
            "pageSize": page_size,
            "total": total,
        }

    def get_by_id(self, id: str) -> Optional[Document]:
        """Get a document by ID"""
        try:
            print(f"Getting {self.model.__name__} with ID {id}")
            return self.model.objects.get(pk=self._parse_pk(id))  
        except ValueError as e:
             
            print(f"Failed to get {self.model.__name__} with ID {id}: {str(e)}")
            return None
        except Exception as e:
            
            if hasattr(e, '__class__') and e.__class__.__name__ == "DoesNotExist":
                print(f"Failed to get {self.model.__name__} with ID {id}: DoesNotExist")
                return None
            raise

    def create(self, data: Dict[str, Any]) -> Document:
        """Create a new document"""
        try:
            print(f"Creating new {self.model.__name__}")
            item = self.model(**data)
            item.save()
            print(f"Created {self.model.__name__} with ID {item.pk}")
            return item
        except Exception as e:
            print(f"Failed to create {self.model.__name__}: {str(e)}")
            raise

    def update(self, id: str, data: Dict[str, Any]) -> Optional[Document]:
        """Update a document by ID"""
        try:
            print(f"Updating {self.model.__name__} with ID {id}")
            item = self.model.objects.get(pk=self._parse_pk(id))  
            for key, value in data.items():
                field = self.model._fields.get(key)
                if isinstance(field, ReferenceField) and isinstance(value, str):
                    ref_model = field.document_type
                    value = ref_model.objects.get(pk=uuid.UUID(value))
                setattr(item, key, value)
            item.save()
            print(f"Updated {self.model.__name__} with ID {id}")
            return item
        except ValueError as e:  
            print(f"Failed to update {self.model.__name__} with ID {id}: {str(e)}")
            return None
        except Exception as e:
           
            if hasattr(e, '__class__') and e.__class__.__name__ == "DoesNotExist":
                print(f"Failed to update {self.model.__name__} with ID {id}: DoesNotExist")
                return None
            raise

    def delete(self, id: str) -> bool:
        """Delete a document by ID"""
        try:
            print(f"Deleting {self.model.__name__} with ID {id}")
            item = self.model.objects.get(pk=self._parse_pk(id))  
            item.delete()
            print(f"Deleted {self.model.__name__} with ID {id}")
            return True
        except ValueError as e:  
            print(f"Failed to delete {self.model.__name__} with ID {id}: {str(e)}")
            return False
        except Exception as e:
            
            if hasattr(e, '__class__') and e.__class__.__name__ == "DoesNotExist":
                print(f"Failed to delete {self.model.__name__} with ID {id}: DoesNotExist")
                return False
            raise

    def get_by_reference(
        self,
        reference_field: str,
        reference_id: str,
        page: int = 1,
        page_size: int = 10,
        sort: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
       
        skip = (page - 1) * page_size

        
        filter_dict = {reference_field: uuid.UUID(reference_id)}

        
        query = self.model.objects.filter(**filter_dict)  

        
        if filters:
            filter_q = self._build_query_from_filters(filters)
            if filter_q:
                query = query.filter(filter_q)

       
        if sort:
            query = query.order_by(sort)  

        total = query.count()
        items = query.skip(skip).limit(page_size)

        return {
            "items": list(items),
            "page": page,
            "pageSize": page_size,
            "total": total,
            f"{reference_field}_id": reference_id,
        }

    def create_many(self, data_list: List[Dict[str, Any]]) -> List[Document]:
        """Create multiple documents at once"""
        print(f"Creating multiple {self.model.__name__} documents")
        items = []
        for data in data_list:
            item = self.model(**data)
            items.append(item)

        
        for item in items:
            item.save()

        print(f"Created {len(items)} {self.model.__name__} documents")
        return items

    def delete_many(self, ids: List[str]) -> int:
        """Delete multiple documents by ID"""
        print(f"Deleting multiple {self.model.__name__} documents")
        deleted_count = 0

        for id in ids:
            try:
                item = self.model.objects.get(pk=self._parse_pk(id))  
                item.delete()
                deleted_count += 1
            except ValueError:
                pass
            except Exception as e:
                if e.__class__.__name__ == "DoesNotExist":
                    pass
                else:
                    raise

        print(f"Deleted {deleted_count} {self.model.__name__} documents")
        return deleted_count

    def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count documents matching the filters"""
        query = self.model.objects  

        if filters:
            filter_q = self._build_query_from_filters(filters)
            if filter_q:
                query = query.filter(filter_q)

        return query.count()

    def _build_query_from_filters(self, filters: Dict[str, Any]) -> Optional[Q]:
        """Build a Q object from a dictionary of filters"""
        if not filters:
            return None

        result_query: Optional[Q] = None

        for field, value in filters.items():
            if result_query is None:
                result_query = Q(**{field: value})
            else:
                result_query = result_query & Q(**{field: value})  

        return result_query
