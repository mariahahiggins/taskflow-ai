"""API integration checks using disposable SQLite databases, never taskflow.db."""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient

from backend import database, workload
from backend.main import app
from backend.models import MAX_SQLITE_ID

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EMPLOYEE = {"name": "Alex Johnson", "available_hours": 40, "experience_level": "Mid"}
TASK = {
    "title": "Prepare report",
    "estimated_hours": 10,
    "deadline": "2026-11-05",
    "priority": "High",
    "difficulty": "Medium",
}


class EmployeeTaskAPITests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="taskflow api ")
        self.addCleanup(temporary.cleanup)
        self.database_path = Path(temporary.name) / "taskflow.db"
        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            connection.executescript(
                (PROJECT_ROOT / "backend" / "schema.sql").read_text(encoding="utf-8")
            )
        self.enterContext(patch.object(database, "DATABASE_PATH", self.database_path))
        calendar = self.enterContext(patch("backend.main.date"))
        calendar.today.return_value = date(2026, 11, 6)
        self.client = self.enterContext(TestClient(app))

    def create_employee(self, **changes):
        response = self.client.post("/employees", json={**EMPLOYEE, **changes})
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def create_task(self, **changes):
        response = self.client.post("/tasks", json={**TASK, **changes})
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def complete_task(self, task):
        values = {key: value for key, value in task.items() if key != "task_id"}
        response = self.client.put(
            f'/tasks/{task["task_id"]}', json={**values, "status": "Completed"}
        )
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_status_documentation_and_all_data_routes(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/docs").status_code, 200)
        specification = self.client.get("/openapi.json").json()
        expected = {
            "/employees": {"get", "post"},
            "/employees/{id}": {"get", "put"},
            "/tasks": {"get", "post"},
            "/tasks/{id}": {"get", "put"},
            "/employees/{id}/workload": {"get"},
            "/workloads": {"get"},
        }
        for path, methods in expected.items():
            self.assertTrue(methods.issubset(specification["paths"][path]))

    def test_empty_lists(self):
        for path in ("/employees", "/tasks"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), [])

    def test_create_list_and_retrieve_employee(self):
        employee = self.create_employee(name=" Alex Johnson ")
        self.assertEqual(employee["status"], "Active")
        self.assertEqual(employee["name"], "Alex Johnson")
        self.assertGreater(employee["employee_id"], 0)
        self.assertEqual(
            self.client.get(f'/employees/{employee["employee_id"]}').json(), employee
        )
        self.assertEqual(self.client.get("/employees").json(), [employee])

    def test_update_employee_and_allow_zero_availability(self):
        employee = self.create_employee()
        values = {**EMPLOYEE, "available_hours": 0, "experience_level": "Senior", "status": "Active"}
        response = self.client.put(f'/employees/{employee["employee_id"]}', json=values)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {**values, "employee_id": employee["employee_id"]})

    def test_deactivate_employee_unassigns_only_active_tasks(self):
        employee = self.create_employee()
        employee_id = employee["employee_id"]
        active_task = self.create_task(employee_id=employee_id)
        completed_task = self.complete_task(self.create_task(title="Finished report", employee_id=employee_id))
        response = self.client.put(f"/employees/{employee_id}", json={**EMPLOYEE, "status": "Inactive"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["status"], "Inactive")
        active = self.client.get(f'/tasks/{active_task["task_id"]}').json()
        completed = self.client.get(f'/tasks/{completed_task["task_id"]}').json()
        self.assertIsNone(active["employee_id"])
        self.assertEqual(completed["employee_id"], employee_id)

    def test_reactivate_employee_does_not_restore_assignments(self):
        employee = self.create_employee()
        employee_id = employee["employee_id"]
        task = self.create_task(employee_id=employee_id)
        self.client.put(f"/employees/{employee_id}", json={**EMPLOYEE, "status": "Inactive"})
        response = self.client.put(f"/employees/{employee_id}", json={**EMPLOYEE, "status": "Active"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["status"], "Active")
        saved_task = self.client.get(f'/tasks/{task["task_id"]}').json()
        self.assertIsNone(saved_task["employee_id"])

    def test_inactive_employee_cannot_receive_active_tasks(self):
        employee = self.create_employee()
        employee_id = employee["employee_id"]
        response = self.client.put(f"/employees/{employee_id}", json={**EMPLOYEE, "status": "Inactive"})
        self.assertEqual(response.status_code, 200, response.text)
        create_response = self.client.post("/tasks", json={**TASK, "employee_id": employee_id})
        self.assertEqual(create_response.status_code, 400)
        task = self.create_task()
        update_response = self.client.put(f'/tasks/{task["task_id"]}', json={**TASK, "status": "Active", "employee_id": employee_id})
        self.assertEqual(update_response.status_code, 400)
        saved_task = self.client.get(f'/tasks/{task["task_id"]}').json()
        self.assertIsNone(saved_task["employee_id"])

    def test_inactive_employee_remains_accessible(self):
        employee = self.create_employee()
        employee_id = employee["employee_id"]
        response = self.client.put(f"/employees/{employee_id}", json={**EMPLOYEE, "status": "Inactive"})
        self.assertEqual(response.status_code, 200, response.text)
        retrieved = self.client.get(f"/employees/{employee_id}")
        self.assertEqual(retrieved.status_code, 200)
        self.assertEqual(retrieved.json()["status"], "Inactive")
        employees = self.client.get("/employees")
        self.assertEqual(employees.status_code, 200)
        self.assertIn(retrieved.json(), employees.json())

    def test_reject_bad_employee_input_without_writing(self):
        cases = [
            {"name": ""},
            {"name": "   "},
            {"name": "A" * 101},
            {"name": "Alex\x00Johnson"},
            {"name": "Alex\nJohnson"},
            {"name": "Alex\tJohnson"},
            {"name": "Alex\x7fJohnson"},
            {"name": "Alex\x85Johnson"},
            {"name": 123},
            {"name": None},
            {"available_hours": -1},
            {"available_hours": True},
            {"available_hours": "40"},
            {"available_hours": None},
            {"available_hours": 168.01},
            {"available_hours": 169},
            {"available_hours": 1e100},
            {"experience_level": "Expert"},
            {"employee_id": 99},
        ]

        for changes in cases:
            with self.subTest(changes=changes):
                response = self.client.post(
                    "/employees", json={**EMPLOYEE, **changes}
                )
                self.assertEqual(response.status_code, 422, response.text)
                self.assertEqual(self.client.get("/employees").json(), [])

    def test_reject_nonfinite_employee_availability(self):
        for value in ("NaN", "Infinity", "-Infinity", "1e309", "-1e309"):
            with self.subTest(value=value):
                body = (
                    '{"name": "Alex Johnson", '
                    f'"available_hours": {value}, '
                    '"experience_level": "Mid"}'
                )

                response = self.client.post(
                    "/employees",
                    content=body,
                    headers={"Content-Type": "application/json"},
                )

                self.assertEqual(response.status_code, 422)
                self.assertEqual(self.client.get("/employees").json(), [])

    def test_employee_name_accepts_maximum_length(self):
        name = "A" * 100
        employee = self.create_employee(name=name)

        self.assertEqual(employee["name"], name)

        response = self.client.get(
            f'/employees/{employee["employee_id"]}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), employee)

    def test_employee_names_accept_unicode_and_punctuation(self):
        names = [
            "José García",
            "Anne-Marie O'Connor",
            "李明",
            "محمد علي",
            "Zoë Müller",
        ]

        for name in names:
            with self.subTest(name=name):
                employee = self.create_employee(name=name)
                self.assertEqual(employee["name"], name)

                response = self.client.get(
                    f'/employees/{employee["employee_id"]}'
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["name"], name)

    def test_employee_availability_accepts_valid_boundaries(self):
        for hours in (0, 0.5, 35.5, 168):
            with self.subTest(hours=hours):
                employee = self.create_employee(available_hours=hours)

                self.assertEqual(employee["available_hours"], hours)

                response = self.client.get(
                    f'/employees/{employee["employee_id"]}'
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["available_hours"], hours
                )

    def test_reject_invalid_employee_updates_without_writing(self):
        employee = self.create_employee()
        employee_id = employee["employee_id"]
        path = f"/employees/{employee_id}"

        task = self.create_task(employee_id=employee_id)
        task_path = f'/tasks/{task["task_id"]}'

        cases = [
            {"name": ""},
            {"name": "   "},
            {"name": "A" * 101},
            {"name": "Alex\x00Johnson"},
            {"name": "Alex\nJohnson"},
            {"name": "Alex\tJohnson"},
            {"name": "Alex\x7fJohnson"},
            {"name": "Alex\x85Johnson"},
            {"available_hours": -1},
            {"available_hours": 168.01},
            {"available_hours": 169},
            {"available_hours": True},
            {"available_hours": "40"},
            {"experience_level": "Expert"},
            {"status": "Pending"},
            {"employee_id": 99},
            {"name": "A" * 101, "status": "Inactive"},
        ]

        for changes in cases:
            with self.subTest(changes=changes):
                response = self.client.put(
                    path,
                    json={**EMPLOYEE, "status": "Active", **changes},
                )

                self.assertEqual(response.status_code, 422, response.text)
                self.assertEqual(self.client.get(path).json(), employee)
                self.assertEqual(self.client.get(task_path).json(), task)

    def test_employee_boundary_update_preserves_response_compatibility(self):
        employee = self.create_employee()
        employee_id = employee["employee_id"]
        path = f"/employees/{employee_id}"

        values = {
            **EMPLOYEE,
            "name": "A" * 100,
            "available_hours": 168,
            "status": "Active",
        }

        response = self.client.put(path, json=values)
        self.assertEqual(response.status_code, 200, response.text)

        expected = {**values, "employee_id": employee_id}

        self.assertEqual(response.json(), expected)
        self.assertEqual(self.client.get(path).json(), expected)
        self.assertEqual(self.client.get("/employees").json(), [expected])

        individual = self.client.get(f"{path}/workload")
        self.assertEqual(individual.status_code, 200, individual.text)
        self.assertEqual(individual.json()["name"], values["name"])
        self.assertEqual(individual.json()["available_hours"], 168)

        team = self.client.get("/workloads")
        self.assertEqual(team.status_code, 200, team.text)
        self.assertEqual(team.json()["total_employees"], 1)
        self.assertEqual(team.json()["employees"][0], individual.json())

    def test_missing_records_are_404_and_bad_path_ids_are_422(self):
        for collection in ("employees", "tasks"):
            for identifier in (999, MAX_SQLITE_ID):
                with self.subTest(collection=collection, identifier=identifier):
                    response = self.client.get(f"/{collection}/{identifier}")
                    self.assertEqual(response.status_code, 404)

            for identifier in ("0", "-1", "abc", "1.5", str(MAX_SQLITE_ID + 1)):
                with self.subTest(collection=collection, identifier=identifier):
                    response = self.client.get(f"/{collection}/{identifier}")
                    self.assertEqual(response.status_code, 422)

    def test_oversized_update_ids_are_rejected(self):
        oversized_id = MAX_SQLITE_ID + 1

        employee = self.create_employee()
        task = self.create_task(employee_id=employee["employee_id"])

        response = self.client.put(
            f"/employees/{oversized_id}",
            json={**EMPLOYEE, "status": "Active"},
        )
        self.assertEqual(response.status_code, 422, response.text)

        response = self.client.put(
            f"/tasks/{oversized_id}",
            json={**TASK, "status": "Active", "employee_id": None},
        )
        self.assertEqual(response.status_code, 422, response.text)

        self.assertEqual(self.client.get("/employees").json(), [employee])
        self.assertEqual(self.client.get("/tasks").json(), [task])

    def test_workload_id_upper_boundary(self):
        response = self.client.get(
            f"/employees/{MAX_SQLITE_ID}/workload"
        )
        self.assertEqual(response.status_code, 404)

        response = self.client.get(
            f"/employees/{MAX_SQLITE_ID + 1}/workload"
        )
        self.assertEqual(response.status_code, 422)

    def test_oversized_task_assignment_ids_are_rejected(self):
        oversized_id = MAX_SQLITE_ID + 1

        response = self.client.post(
            "/tasks",
            json={**TASK, "employee_id": oversized_id},
        )
        self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self.client.get("/tasks").json(), [])

        employee = self.create_employee()
        task = self.create_task(employee_id=employee["employee_id"])
        path = f'/tasks/{task["task_id"]}'

        response = self.client.put(
            path,
            json={
                **TASK,
                "status": "Active",
                "employee_id": oversized_id,
            },
        )
        self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self.client.get(path).json(), task)

    def test_task_defaults_and_date_serialization(self):
        task = self.create_task()
        self.assertEqual(task["status"], "Active")
        self.assertIsNone(task["employee_id"])
        self.assertEqual(task["deadline"], "2026-11-05")
        self.assertEqual(self.client.get(f'/tasks/{task["task_id"]}').json(), task)
        self.assertEqual(self.client.get("/tasks").json(), [task])

    def test_create_task_assigned_to_existing_employee(self):
        employee = self.create_employee()
        task = self.create_task(employee_id=employee["employee_id"])
        self.assertEqual(task["employee_id"], employee["employee_id"])

    def test_new_tasks_must_start_active(self):
        response = self.client.post("/tasks", json={**TASK, "status": "Completed"})
        self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get("/tasks").json(), [])
        self.assertEqual(self.create_task(status="Active")["status"], "Active")

    def test_reject_unknown_assignment_without_saving_task(self):
        response = self.client.post("/tasks", json={**TASK, "employee_id": 999})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Employee does not exist.")
        self.assertEqual(self.client.get("/tasks").json(), [])

    def test_reject_bad_task_input_without_writing(self):
        cases = [
            {"title": "   "}, {"estimated_hours": 0}, {"estimated_hours": -2},
            {"estimated_hours": True}, {"deadline": "2026-02-30"},
            {"priority": "Urgent"}, {"difficulty": "Difficult"},
            {"status": "Pending"}, {"employee_id": 0}, {"employee_id": True},
            {"task_id": 99},
        ]
        for changes in cases:
            with self.subTest(changes=changes):
                self.assertEqual(
                    self.client.post("/tasks", json={**TASK, **changes}).status_code, 422
                )
        self.assertEqual(self.client.get("/tasks").json(), [])

    def test_reject_task_security_input_without_writing(self):
        invalid_values = [
            {"title": "A" * 201},
            {"title": "Task\x00title"},
            {"title": "Task\ntitle"},
            {"title": "Task\ttitle"},
            {"title": "Task\x7ftitle"},
            {"title": "Task\x85title"},
            {"title": 123},
            {"title": None},
            {"estimated_hours": 8760.01},
            {"estimated_hours": 8761},
            {"estimated_hours": 1e100},
            {"estimated_hours": "10"},
            {"estimated_hours": None},
        ]

        for changes in invalid_values:
            with self.subTest(changes=changes):
                response = self.client.post(
                    "/tasks",
                    json={**TASK, **changes},
                )
                self.assertEqual(response.status_code, 422, response.text)
                self.assertEqual(self.client.get("/tasks").json(), [])

    def test_task_accepts_valid_boundaries(self):
        for title, hours in (
            ("A", 0.5),
            ("A" * 200, 8760),
        ):
            with self.subTest(title=title, hours=hours):
                task = self.create_task(
                    title=title,
                    estimated_hours=hours,
                )

                response = self.client.get(
                    f'/tasks/{task["task_id"]}'
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["title"], title)
                self.assertEqual(
                    response.json()["estimated_hours"], hours
                )

    def test_task_titles_accept_unicode_and_punctuation(self):
        titles = (
            "Review client's report",
            "Prepare résumé – final version",
            "更新项目文档",
            "Review report (Phase 2)",
        )

        for title in titles:
            with self.subTest(title=title):
                task = self.create_task(title=title)

                response = self.client.get(
                    f'/tasks/{task["task_id"]}'
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["title"], title)

    def test_reject_invalid_task_updates_without_writing(self):
        employee = self.create_employee()
        task = self.create_task(employee_id=employee["employee_id"])
        path = f'/tasks/{task["task_id"]}'

        invalid_values = [
            {"title": "A" * 201},
            {"title": "Task\x00title"},
            {"title": "Task\ntitle"},
            {"title": "Task\ttitle"},
            {"estimated_hours": 8761},
            {"estimated_hours": 0},
            {"estimated_hours": -1},
            {"estimated_hours": True},
            {"estimated_hours": "10"},
            {"estimated_hours": None},
            {"title": "", "status": "Completed"},
            {"estimated_hours": 8761, "employee_id": None},
        ]

        for changes in invalid_values:
            with self.subTest(changes=changes):
                response = self.client.put(
                    path,
                    json={
                        **TASK,
                        "status": "Active",
                        "employee_id": employee["employee_id"],
                        **changes,
                    },
                )

                self.assertEqual(response.status_code, 422, response.text)
                self.assertEqual(self.client.get(path).json(), task)

    def test_reject_nonfinite_task_hours(self):
        for value in ("NaN", "Infinity", "-Infinity", "1e309", "-1e309"):
            with self.subTest(value=value):
                body = (
                    '{"title": "Prepare report", '
                    f'"estimated_hours": {value}, '
                    '"deadline": "2026-11-05", '
                    '"priority": "High", '
                    '"difficulty": "Medium"}'
                )

                response = self.client.post(
                    "/tasks",
                    content=body,
                    headers={"Content-Type": "application/json"},
                )

                self.assertEqual(response.status_code, 422)
                self.assertEqual(self.client.get("/tasks").json(), [])

    def test_reject_invalid_deadlines_without_writing(self):
        invalid_deadlines = [
            "",
            " ",
            "2026-02-30",
            "2026-02-29",
            "2026-13-01",
            "2026-00-01",
            "2026-11-00",
            "2026-1-5",
            "11/05/2026",
            "20261105",
            "2026-11-05T00:00:00",
            "2026-11-05T00:00:00Z",
            " 2026-11-05 ",
            "2026-11-05\n",
            "1793836800",
            1793836800,
            1793836800.0,
            True,
            None,
            [],
            {},
        ]

        for deadline in invalid_deadlines:
            with self.subTest(deadline=deadline):
                response = self.client.post(
                    "/tasks",
                    json={**TASK, "deadline": deadline},
                )

                self.assertEqual(
                    response.status_code, 422, response.text
                )
                self.assertEqual(
                    self.client.get("/tasks").json(), []
                )

    def test_task_accepts_valid_deadlines(self):
        valid_deadlines = [
            "0001-01-01",
            "2020-01-01",
            "2026-11-06",
            "2026-12-31",
            "2027-01-01",
            "2028-02-29",
            "9999-12-31",
        ]

        for deadline in valid_deadlines:
            with self.subTest(deadline=deadline):
                task = self.create_task(deadline=deadline)

                self.assertEqual(task["deadline"], deadline)

                response = self.client.get(
                    f'/tasks/{task["task_id"]}'
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["deadline"], deadline
                )

    def test_reject_invalid_deadline_updates(self):
        employee = self.create_employee()

        task = self.create_task(
            employee_id=employee["employee_id"]
        )

        invalid_deadlines = [
            "",
            "2026-02-30",
            "2026-1-5",
            "11/05/2026",
            "2026-11-05T00:00:00",
            " 2026-11-05 ",
            1793836800,
            True,
            None,
        ]

        for deadline in invalid_deadlines:
            with self.subTest(deadline=deadline):
                response = self.client.put(
                    f'/tasks/{task["task_id"]}',
                    json={
                        **TASK,
                        "title": "Modified task",
                        "deadline": deadline,
                        "status": "Completed",
                        "employee_id": None,
                    },
                )

                self.assertEqual(
                    response.status_code, 422, response.text
                )

                stored = self.client.get(
                    f'/tasks/{task["task_id"]}'
                )

                self.assertEqual(stored.status_code, 200)
                self.assertEqual(stored.json(), task)

    def test_accept_valid_deadline_updates(self):
        employee = self.create_employee()

        task = self.create_task(
            employee_id=employee["employee_id"]
        )

        for deadline in (
            "2020-01-01",
            "2028-02-29",
            "9999-12-31",
        ):
            with self.subTest(deadline=deadline):
                response = self.client.put(
                    f'/tasks/{task["task_id"]}',
                    json={
                        **TASK,
                        "deadline": deadline,
                        "status": "Active",
                        "employee_id": employee["employee_id"],
                    },
                )

                self.assertEqual(
                    response.status_code, 200, response.text
                )

                expected = {**task, "deadline": deadline}

                self.assertEqual(response.json(), expected)

                stored = self.client.get(
                    f'/tasks/{task["task_id"]}'
                )

                self.assertEqual(stored.status_code, 200)
                self.assertEqual(stored.json(), expected)

    def test_task_update_can_complete_reassign_and_unassign(self):
        first = self.create_employee()
        second = self.create_employee(name="Taylor Kim")
        task = self.create_task(employee_id=first["employee_id"])
        values = {**TASK, "status": "Completed", "employee_id": second["employee_id"]}
        response = self.client.put(f'/tasks/{task["task_id"]}', json=values)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "Completed")
        self.assertEqual(response.json()["employee_id"], second["employee_id"])
        response = self.client.put(
            f'/tasks/{task["task_id"]}', json={**values, "employee_id": None}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()["employee_id"])
        self.assertEqual(response.json()["status"], "Completed")

    def test_incomplete_put_does_not_reset_existing_data(self):
        employee = self.create_employee()
        task = self.complete_task(self.create_task(employee_id=employee["employee_id"]))
        self.assertEqual(task["status"], "Completed")
        employee_path = f'/employees/{employee["employee_id"]}'
        task_path = f'/tasks/{task["task_id"]}'
        self.assertEqual(self.client.put(employee_path, json={"name": "Changed"}).status_code, 422)
        for values in ({**TASK}, {**TASK, "status": "Active"}, {**TASK, "employee_id": None}):
            self.assertEqual(self.client.put(task_path, json=values).status_code, 422)
        self.assertEqual(self.client.get(employee_path).json(), employee)
        self.assertEqual(self.client.get(task_path).json(), task)

    def test_invalid_assignment_update_preserves_existing_record(self):
        employee = self.create_employee()
        task = self.create_task(employee_id=employee["employee_id"])
        values = {**TASK, "title": "Changed", "status": "Completed", "employee_id": 999}
        task_path = f'/tasks/{task["task_id"]}'
        self.assertEqual(self.client.put(task_path, json=values).status_code, 400)
        self.assertEqual(self.client.get(task_path).json(), task)

    def test_update_missing_records_does_not_create_them(self):
        self.assertEqual(self.client.put("/employees/999", json={**EMPLOYEE, "status": "Active"}).status_code, 404)
        values = {**TASK, "status": "Active", "employee_id": None}
        self.assertEqual(self.client.put("/tasks/999", json=values).status_code, 404)
        self.assertEqual(self.client.get("/employees").json(), [])
        self.assertEqual(self.client.get("/tasks").json(), [])

    def test_records_persist_for_new_clients(self):
        employee = self.create_employee()
        task = self.create_task(employee_id=employee["employee_id"])
        with TestClient(app) as other_client:
            self.assertEqual(other_client.get("/employees").json(), [employee])
            self.assertEqual(other_client.get("/tasks").json(), [task])
        with closing(sqlite3.connect(self.database_path)) as connection, connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM tasks").fetchone()[0], 1)

    def test_names_are_stored_as_data_not_sql(self):
        name = "Robert'); DROP TABLE employees;--"
        employee = self.create_employee(name=name)
        self.assertEqual(employee["name"], name)
        self.assertEqual(len(self.client.get("/employees").json()), 1)
        self.assertEqual(self.client.get("/tasks").status_code, 200)

    def test_missing_database_reports_503_without_creating_a_file(self):
        missing = self.database_path.with_name("not-initialized.db")
        with patch.object(database, "DATABASE_PATH", missing):
            for path in ("/employees", "/employees/1/workload", "/workloads"):
                with self.subTest(path=path):
                    self.assertEqual(self.client.get(path).status_code, 503)
            self.assertEqual(self.client.get("/health").status_code, 200)
            self.assertFalse(missing.exists())

    def test_individual_workload_counts_active_assigned_tasks_and_conflicts(self):
        employee_id = self.create_employee(available_hours=5)["employee_id"]
        other_id = self.create_employee(name="Taylor Kim")["employee_id"]
        self.create_task(employee_id=employee_id, estimated_hours=2)
        self.create_task(
            employee_id=employee_id, estimated_hours=3, deadline="2026-11-06"
        )
        self.complete_task(self.create_task(employee_id=employee_id))
        self.create_task(employee_id=other_id)
        self.create_task()

        response = self.client.get(f"/employees/{employee_id}/workload")
        self.assertEqual(response.status_code, 200, response.text)
        summary = response.json()
        self.assertEqual(summary["employee_id"], employee_id)
        self.assertEqual(summary["outstanding_hours"], 5)
        self.assertEqual(summary["active_task_count"], 2)
        self.assertEqual(summary["overdue_task_count"], 1)
        self.assertEqual(summary["within_1_week_count"], 1)
        self.assertAlmostEqual(summary["one_week_utilization"], 5 / 6 * 100)
        self.assertAlmostEqual(summary["two_week_utilization"], 5 / 11 * 100)
        self.assertEqual(summary["deadline_conflicts"], [
            {
                "deadline": "2026-11-05",
                "required_hours": 2,
                "available_hours": 0,
                "shortfall_hours": 2,
                "type": "overdue",
                "task_title": "Prepare report"
            },
            {
                "deadline": "2026-11-06",
                "required_hours": 5,
                "available_hours": 1,
                "shortfall_hours": 4,
                "type": "capacity",
                "task_title": None
            },
        ])
        self.assertEqual(summary["this_week_hours"], 5)
        self.assertEqual(summary["next_week_hours"], 0)
        self.assertEqual(summary["later_hours"], 0)

    def test_extreme_task_deadline_does_not_break_workloads(self):
        employee = self.create_employee()

        task = self.create_task(
            deadline="9999-12-31",
            estimated_hours=10,
            employee_id=employee["employee_id"],
        )

        response = self.client.get(
            f'/employees/{employee["employee_id"]}/workload'
        )

        self.assertEqual(response.status_code, 200, response.text)

        summary = response.json()

        self.assertEqual(summary["outstanding_hours"], 10)
        self.assertEqual(summary["active_task_count"], 1)
        self.assertEqual(summary["after_2_weeks_count"], 1)
        self.assertEqual(summary["later_hours"], 10)
        self.assertEqual(summary["deadline_conflicts"], [])
        self.assertEqual(summary["one_week_utilization"], 0)
        self.assertEqual(summary["two_week_utilization"], 0)

        response = self.client.get("/workloads")

        self.assertEqual(response.status_code, 200, response.text)

        team = response.json()

        self.assertEqual(team["outstanding_hours"], 10)
        self.assertEqual(team["active_tasks"], 1)
        self.assertEqual(team["total_deadline_conflicts"], 0)
        self.assertEqual(team["employees"], [summary])
        self.assertEqual(team["upcoming_deadlines"], [task])

    def test_workload_requires_a_valid_existing_employee(self):
        missing = self.client.get("/employees/999/workload")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["detail"], "Employee not found.")
        self.assertEqual(self.client.get("/employees/0/workload").status_code, 422)

    def test_team_workload_includes_fairness_and_unassigned_tasks(self):
        assigned_id = self.create_employee()["employee_id"]
        idle_id = self.create_employee(name="Taylor Kim")["employee_id"]
        zero_capacity_id = self.create_employee(
            name="Riley Chen", available_hours=0
        )["employee_id"]
        today = date(2026, 11, 6)
        days_until_next_monday = 7 - today.weekday()
        next_monday = today + timedelta(days=days_until_next_monday)

        assigned = self.create_task(
            employee_id=assigned_id,
            deadline=next_monday.isoformat(),
            difficulty="Hard"
        )
        unassigned = self.create_task(estimated_hours=4, difficulty="Hard")
        self.complete_task(self.create_task(employee_id=idle_id, difficulty="Hard"))
        self.complete_task(self.create_task())

        response = self.client.get("/workloads")
        self.assertEqual(response.status_code, 200, response.text)
        summary = response.json()
        self.assertEqual(summary["total_employees"], 3)
        self.assertEqual(summary["active_tasks"], 2)
        self.assertEqual(summary["unassigned_tasks"], 1)
        self.assertEqual(summary["outstanding_hours"], 10)
        self.assertEqual(summary["overdue_tasks"], 1)
        self.assertEqual(summary["total_deadline_conflicts"], 0)
        self.assertEqual(summary["upcoming_deadlines"], [unassigned, assigned])
        employees = {item["employee_id"]: item for item in summary["employees"]}
        self.assertEqual(employees[assigned_id]["this_week_hours"], 0)
        self.assertEqual(employees[assigned_id]["next_week_hours"], 10)
        self.assertEqual(employees[assigned_id]["later_hours"], 0)
        self.assertIsNone(employees[zero_capacity_id]["one_week_utilization"])
        self.assertIsNone(employees[zero_capacity_id]["two_week_utilization"])
        fairness = summary["fairness"]
        self.assertAlmostEqual(fairness["one_week_utilization_spread"], 10 / 48 * 100)
        self.assertAlmostEqual(fairness["two_week_utilization_spread"], 10 / 88 * 100)
        counts = {
            str(assigned_id): {"count": 1, "hours": 10},
            str(idle_id): {"count": 0, "hours": 0},
            str(zero_capacity_id): {"count": 0, "hours": 0},
        }
        self.assertEqual(fairness["high_priority_tasks"], counts)
        self.assertEqual(fairness["difficult_tasks"], counts)

    def test_empty_team_workload(self):
        response = self.client.get("/workloads")
        self.assertEqual(response.status_code, 200, response.text)
        summary = response.json()
        self.assertEqual(summary["total_employees"], 0)
        self.assertEqual(summary["active_tasks"], 0)
        self.assertEqual(summary["unassigned_tasks"], 0)
        self.assertEqual(summary["employees"], [])
        self.assertEqual(summary["upcoming_deadlines"], [])
        self.assertEqual(summary["fairness"]["high_priority_tasks"], {})
        self.assertIsNone(summary["fairness"]["one_week_utilization_spread"])

    def test_workload_responses_have_openapi_models(self):
        specification = self.client.get("/openapi.json").json()
        expected = {
            "/employees/{id}/workload": "EmployeeWorkloadResponse",
            "/workloads": "TeamWorkloadResponse",
        }
        for path, model in expected.items():
            with self.subTest(path=path):
                schema = specification["paths"][path]["get"]["responses"]["200"][
                    "content"
                ]["application/json"]["schema"]
                self.assertEqual(schema["$ref"], f"#/components/schemas/{model}")
        team = specification["components"]["schemas"]["TeamWorkloadResponse"]
        self.assertEqual(
            team["properties"]["fairness"]["$ref"],
            "#/components/schemas/TeamFairnessResponse",
        )

    def test_workload_responses_validate_calculation_outputs(self):
        employee_id = self.create_employee()["employee_id"]
        cases = [
            (
                f"/employees/{employee_id}/workload",
                "get_employee_workload_summary",
                "active_task_count",
            ),
            ("/workloads", "get_team_workload_summary", "active_tasks"),
        ]
        for path, function, field in cases:
            with self.subTest(path=path):
                valid = self.client.get(path).json()
                with patch.object(workload, function, return_value={**valid, field: -1}):
                    with self.assertRaises(ResponseValidationError) as error:
                        self.client.get(path)
                self.assertIn(
                    ("response", field),
                    [detail["loc"] for detail in error.exception.errors()],
                )

    def test_reject_nonfinite_employee_availability_updates(self):
        employee = self.create_employee()
        task = self.create_task(
            employee_id=employee["employee_id"]
        )

        path = f'/employees/{employee["employee_id"]}'

        for value in ("NaN", "Infinity", "-Infinity", "1e309", "-1e309"):
            with self.subTest(value=value):
                body = (
                    '{"name": "Changed name", '
                    f'"available_hours": {value}, '
                    '"experience_level": "Senior", '
                    '"status": "Inactive"}'
                )

                response = self.client.put(
                    path,
                    content=body,
                    headers={"Content-Type": "application/json"},
                )

                self.assertEqual(response.status_code, 422)
                self.assertEqual(
                    self.client.get(path).json(), employee
                )
                self.assertEqual(
                    self.client.get(f'/tasks/{task["task_id"]}').json(),
                    task
                )

    def test_reject_nonfinite_task_hours_updates(self):
        employee = self.create_employee()
        task = self.create_task(
            employee_id=employee["employee_id"]
        )

        path = f'/tasks/{task["task_id"]}'

        for value in ("NaN", "Infinity", "-Infinity", "1e309", "-1e309"):
            with self.subTest(value=value):
                body = (
                    '{"title": "Changed title", '
                    f'"estimated_hours": {value}, '
                    '"deadline": "2026-11-05", '
                    '"priority": "High", '
                    '"difficulty": "Medium", '
                    '"status": "Completed", '
                    '"employee_id": null}'
                )

                response = self.client.put(
                    path,
                    content=body,
                    headers={"Content-Type": "application/json"},
                )

                self.assertEqual(response.status_code, 422)
                self.assertEqual(
                    self.client.get(path).json(), task
                )

    def test_validation_errors_do_not_expose_raw_input(self):
        sensitive_value = "PRIVATE_TEST_VALUE_123"

        response = self.client.post(
            "/employees",
            json={
                **EMPLOYEE,
                "available_hours": sensitive_value,
            },
        )

        self.assertEqual(response.status_code, 422)
        self.assertNotIn(sensitive_value, response.text)

        errors = response.json()["detail"]
        self.assertTrue(errors)

        for error in errors:
            self.assertNotIn("input", error)
            self.assertNotIn("ctx", error)

        self.assertEqual(
            self.client.get("/employees").json(), []
        )

    def test_database_integrity_error_returns_safe_400(self):
        with patch.object(
            database,
            "add_employee",
            side_effect=sqlite3.IntegrityError(
                "Sensitive internal database information"
            ),
        ):
            response = self.client.post(
                "/employees", json=EMPLOYEE
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "The data violates a database constraint."
        )
        self.assertNotIn("Sensitive", response.text)
        self.assertEqual(
            self.client.get("/employees").json(), []
        )

    def test_foreign_key_constraint_error_returns_safe_400(self):
        error = sqlite3.IntegrityError(
            "FOREIGN KEY constraint failed"
        )
        error.sqlite_errorcode = sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY

        with patch.object(
            database,
            "add_task",
            side_effect=error,
        ):
            response = self.client.post("/tasks", json=TASK)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "The assigned employee does not exist."
        )
        self.assertEqual(
            self.client.get("/tasks").json(), []
        ) 

    def test_database_operational_error_returns_safe_503(self):
        with patch.object(
            database,
            "get_employees",
            side_effect=sqlite3.OperationalError(
                "Sensitive internal database path"
            ),
        ):
            response = self.client.get("/employees")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json()["detail"],
            "Database unavailable. Confirm it has been initialized and try again."
        )
        self.assertNotIn("Sensitive", response.text)


if __name__ == "__main__":
    unittest.main()
