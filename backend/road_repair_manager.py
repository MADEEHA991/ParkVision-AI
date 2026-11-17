from pathlib import Path
from datetime import datetime

from database.db_connection import get_connection


class RoadRepairManager:

    VALID_STATUSES = {
        "pending",
        "assigned",
        "in_progress",
        "completed",
        "verified"
    }

    VALID_EVIDENCE_TYPES = {
        "before",
        "after",
        "other"
    }

    def get_reports(self):
        """Return road damage reports with their latest repair assignment."""

        connection = get_connection()

        try:
            reports = connection.execute("""
                SELECT
                    r.id AS report_id,
                    r.report_uid,
                    r.reported_at,
                    r.image_name,
                    r.video_name,
                    r.damage_type,
                    r.total_detections,
                    r.report_status,

                    a.id AS assignment_id,
                    a.assigned_team,
                    a.assigned_at,
                    a.expected_completion,
                    a.completed_at,
                    a.repair_status,
                    a.remarks

                FROM road_damage_reports AS r

                LEFT JOIN repair_assignments AS a
                    ON a.id = (
                        SELECT MAX(id)
                        FROM repair_assignments
                        WHERE report_id = r.id
                    )

                ORDER BY r.reported_at DESC
            """).fetchall()

            return [dict(report) for report in reports]

        finally:
            connection.close()

    def assign_repair(
        self,
        report_id,
        assigned_team,
        expected_completion=None,
        remarks=None
    ):
        """Assign a repair team to a road damage report."""

        assigned_team = assigned_team.strip()

        if not assigned_team:
            raise ValueError("Repair team name is required.")

        connection = get_connection()

        try:
            report = connection.execute(
                "SELECT id FROM road_damage_reports WHERE id = ?",
                (report_id,)
            ).fetchone()

            if report is None:
                raise ValueError("Road damage report not found.")

            assigned_at = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            with connection:
                cursor = connection.execute("""
                    INSERT INTO repair_assignments (
                        report_id,
                        assigned_team,
                        assigned_at,
                        expected_completion,
                        repair_status,
                        remarks
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    report_id,
                    assigned_team,
                    assigned_at,
                    expected_completion,
                    "assigned",
                    remarks
                ))

                assignment_id = cursor.lastrowid

                connection.execute("""
                    UPDATE road_damage_reports
                    SET report_status = 'assigned'
                    WHERE id = ?
                """, (report_id,))

            return assignment_id

        finally:
            connection.close()

    def update_repair_status(
        self,
        assignment_id,
        status,
        remarks=None
    ):
        """Update the status of a repair assignment."""

        status = status.strip().lower()

        if status not in self.VALID_STATUSES:
            raise ValueError(
                f"Invalid repair status: {status}"
            )

        connection = get_connection()

        try:
            assignment = connection.execute("""
                SELECT report_id
                FROM repair_assignments
                WHERE id = ?
            """, (assignment_id,)).fetchone()

            if assignment is None:
                raise ValueError("Repair assignment not found.")

            completed_at = None

            if status in {"completed", "verified"}:
                completed_at = datetime.now().astimezone().isoformat(
                    timespec="seconds"
                )

            with connection:
                connection.execute("""
                    UPDATE repair_assignments
                    SET repair_status = ?,
                        remarks = COALESCE(?, remarks),
                        completed_at = ?
                    WHERE id = ?
                """, (
                    status,
                    remarks,
                    completed_at,
                    assignment_id
                ))

                connection.execute("""
                    UPDATE road_damage_reports
                    SET report_status = ?
                    WHERE id = ?
                """, (
                    status,
                    assignment["report_id"]
                ))

            return True

        finally:
            connection.close()

    def add_repair_evidence(
        self,
        report_id,
        evidence_type,
        local_file_path,
        cloudinary_public_id=None,
        cloudinary_url=None,
        remarks=None
    ):
        """Save repair evidence details in SQLite."""

        evidence_type = evidence_type.strip().lower()
        local_file_path = Path(local_file_path)

        if evidence_type not in self.VALID_EVIDENCE_TYPES:
            raise ValueError(
                "Evidence type must be before, after or other."
            )

        if not local_file_path.is_file():
            raise FileNotFoundError(
                f"Evidence file not found: {local_file_path}"
            )

        uploaded_at = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        connection = get_connection()

        try:
            report = connection.execute(
                "SELECT id FROM road_damage_reports WHERE id = ?",
                (report_id,)
            ).fetchone()

            if report is None:
                raise ValueError("Road damage report not found.")

            with connection:
                cursor = connection.execute("""
                    INSERT INTO repair_evidence (
                        report_id,
                        evidence_type,
                        local_file_path,
                        cloudinary_public_id,
                        cloudinary_url,
                        uploaded_at,
                        remarks
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    report_id,
                    evidence_type,
                    str(local_file_path),
                    cloudinary_public_id,
                    cloudinary_url,
                    uploaded_at,
                    remarks
                ))

            return cursor.lastrowid

        finally:
            connection.close()

    def get_repair_evidence(self, report_id):
        """Return all evidence associated with a report."""

        connection = get_connection()

        try:
            evidence = connection.execute("""
                SELECT *
                FROM repair_evidence
                WHERE report_id = ?
                ORDER BY uploaded_at DESC
            """, (report_id,)).fetchall()

            return [dict(item) for item in evidence]

        finally:
            connection.close()

    def get_summary(self):
        """Return repair counts grouped by status."""

        connection = get_connection()

        try:
            rows = connection.execute("""
                SELECT
                    report_status,
                    COUNT(*) AS total
                FROM road_damage_reports
                GROUP BY report_status
            """).fetchall()

            summary = {
                "reported": 0,
                "assigned": 0,
                "pending": 0,
                "in_progress": 0,
                "completed": 0,
                "verified": 0
            }

            for row in rows:
                status = row["report_status"]

                if status in summary:
                    summary[status] = row["total"]

            summary["total_reports"] = sum(
                summary.values()
            )

            return summary

        finally:
            connection.close()