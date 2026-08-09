"""
Complaint Entity Class - OOP Architecture
Represents a single civic complaint with all required fields.
"""

from datetime import datetime
from typing import Optional, Dict, Any
import uuid


class Complaint:
    """Core entity representing a citizen civic complaint."""

    VALID_CATEGORIES = [
        "Road", "Water", "Waste", "Electricity",
        "Drainage", "Safety", "Other"
    ]

    VALID_PRIORITIES = ["Low", "Medium", "High", "Critical"]

    VALID_STATUSES = [
        "Open", "Assigned", "In Progress", "Resolved"
    ]

    DEPARTMENTS = {
        "Road": "Public Works Department",
        "Water": "Water Supply & Sewerage Board",
        "Waste": "Sanitation Department",
        "Electricity": "Electricity Board",
        "Drainage": "Municipal Drainage Authority",
        "Safety": "Public Safety / Police",
        "Other": "General Municipal Services"
    }

    def __init__(
        self,
        description: str,
        location: str,
        category: str = "Other",
        priority: str = "Medium",
        status: str = "Open",
        assigned_department: Optional[str] = None,
        ai_output: Optional[Dict[str, Any]] = None,
        complaint_id: Optional[str] = None,
        date: Optional[str] = None,
        citizen_name: str = "Anonymous"
    ):
        self.complaint_id = complaint_id or str(uuid.uuid4())[:8].upper()
        self.description = description.strip()
        self.location = location.strip()
        self.category = category if category in self.VALID_CATEGORIES else "Other"
        self.priority = priority if priority in self.VALID_PRIORITIES else "Medium"
        self.status = status if status in self.VALID_STATUSES else "Open"
        self.assigned_department = assigned_department or self.DEPARTMENTS.get(self.category, "General Municipal Services")
        self.ai_output = ai_output or {}
        self.date = date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.citizen_name = citizen_name

    def to_dict(self) -> Dict[str, Any]:
        """Convert complaint object to dictionary for storage/display."""
        return {
            "complaint_id": self.complaint_id,
            "description": self.description,
            "location": self.location,
            "category": self.category,
            "priority": self.priority,
            "status": self.status,
            "assigned_department": self.assigned_department,
            "ai_output": self.ai_output,
            "date": self.date,
            "citizen_name": self.citizen_name
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Complaint":
        """Create Complaint object from dictionary."""
        return cls(
            description=data.get("description", ""),
            location=data.get("location", ""),
            category=data.get("category", "Other"),
            priority=data.get("priority", "Medium"),
            status=data.get("status", "Open"),
            assigned_department=data.get("assigned_department"),
            ai_output=data.get("ai_output", {}),
            complaint_id=data.get("complaint_id"),
            date=data.get("date"),
            citizen_name=data.get("citizen_name", "Anonymous")
        )

    def update_status(self, new_status: str) -> bool:
        """Update complaint status with validation."""
        if new_status in self.VALID_STATUSES:
            self.status = new_status
            return True
        return False

    def assign_department(self, department: str) -> None:
        """Assign or reassign responsible department."""
        self.assigned_department = department

    def __repr__(self) -> str:
        return f"Complaint(id={self.complaint_id}, category={self.category}, priority={self.priority}, status={self.status})"
