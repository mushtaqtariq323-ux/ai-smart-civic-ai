"""
ComplaintManager Class - Business logic layer.
Coordinates between AIAnalyzer, DatabaseManager and Complaint entities.
"""

from typing import List, Optional, Dict, Any
from .complaint import Complaint
from .ai_analyzer import AIAnalyzer
from .database import DatabaseManager


class ComplaintManager:
    """
    High-level service that handles the complete complaint lifecycle:
    Submit → AI Analyze → Store → Manage → Analyze (stats)
    """

    def __init__(self, db_path: str = "data/civic_complaints.db"):
        self.ai = AIAnalyzer()
        self.db = DatabaseManager(db_path)

    def submit_complaint(
        self,
        description: str,
        location: str,
        citizen_name: str = "Anonymous"
    ) -> Dict[str, Any]:
        """
        Full pipeline:
        1. Validate input
        2. Run AI analysis
        3. Create Complaint object
        4. Persist to database
        5. Return result
        """
        # Basic validation
        if not description or len(description.strip()) < 10:
            return {
                "success": False,
                "error": "Please provide a detailed complaint (at least 10 characters)."
            }
        if not location or len(location.strip()) < 3:
            return {
                "success": False,
                "error": "Please provide a valid location."
            }

        try:
            # Step: AI Analysis
            ai_result = self.ai.analyze(description, location)

            # Step: Create Complaint entity
            complaint = Complaint(
                description=description,
                location=location,
                category=ai_result["category"],
                priority=ai_result["priority"],
                status="Open",
                assigned_department=Complaint.DEPARTMENTS.get(
                    ai_result["category"], "General Municipal Services"
                ),
                ai_output=ai_result,
                citizen_name=citizen_name
            )

            # Step: Store
            saved = self.db.add_complaint(complaint)
            if not saved:
                return {
                    "success": False,
                    "error": "Failed to save complaint to database."
                }

            return {
                "success": True,
                "complaint": complaint.to_dict(),
                "ai_result": ai_result,
                "message": "Complaint submitted successfully and analyzed by AI."
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error during submission: {str(e)}"
            }

    def get_all(self) -> List[Complaint]:
        return self.db.get_all_complaints()

    def get_by_id(self, complaint_id: str) -> Optional[Complaint]:
        return self.db.get_complaint_by_id(complaint_id)

    def update_status(self, complaint_id: str, new_status: str) -> bool:
        complaint = self.db.get_complaint_by_id(complaint_id)
        if not complaint:
            return False
        if complaint.update_status(new_status):
            return self.db.update_complaint(complaint)
        return False

    def assign_department(self, complaint_id: str, department: str) -> bool:
        complaint = self.db.get_complaint_by_id(complaint_id)
        if not complaint:
            return False
        complaint.assign_department(department)
        return self.db.update_complaint(complaint)

    def filter(
        self,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Complaint]:
        return self.db.filter_complaints(category, priority, status, search)

    def get_statistics(self) -> Dict[str, Any]:
        """Return statistics for dashboard + extra derived metrics."""
        stats = self.db.get_stats()
        complaints = self.get_all()

        # Extra statistics
        if complaints:
            # Priority distribution percentages
            total = stats["total"]
            stats["priority_pct"] = {
                k: round(v / total * 100, 1)
                for k, v in stats["by_priority"].items()
            }
            stats["category_pct"] = {
                k: round(v / total * 100, 1)
                for k, v in stats["by_category"].items()
            }

            # Most common category & priority
            stats["most_common_category"] = max(
                stats["by_category"], key=stats["by_category"].get
            ) if stats["by_category"] else "N/A"
            stats["most_common_priority"] = max(
                stats["by_priority"], key=stats["by_priority"].get
            ) if stats["by_priority"] else "N/A"

            # Open vs Resolved ratio
            open_count = stats["by_status"].get("Open", 0) + stats["by_status"].get("Assigned", 0) + stats["by_status"].get("In Progress", 0)
            resolved = stats["by_status"].get("Resolved", 0)
            stats["open_count"] = open_count
            stats["resolved_count"] = resolved
            stats["resolution_rate"] = round(resolved / total * 100, 1) if total else 0
        else:
            stats["priority_pct"] = {}
            stats["category_pct"] = {}
            stats["most_common_category"] = "N/A"
            stats["most_common_priority"] = "N/A"
            stats["open_count"] = 0
            stats["resolved_count"] = 0
            stats["resolution_rate"] = 0

        return stats

    def get_ai_info(self) -> Dict[str, str]:
        return self.ai.get_model_info()
