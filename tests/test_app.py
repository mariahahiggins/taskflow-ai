"""Automated tests for the TaskFlow AI Streamlit interface."""

import unittest
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import requests
from streamlit.testing.v1 import AppTest

from frontend import api_client


APP_PATH = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "app.py"
)


class TestStreamlitApp(unittest.TestCase):

    def setUp(self):
        self.today = date.today()
        self.deadline = (
            self.today + timedelta(days=7)
        ).isoformat()

        self.employees = [
            {
                "employee_id": 1,
                "name": "Sarah",
                "available_hours": 40.0,
                "experience_level": "Senior",
                "status": "Active",
            },
            {
                "employee_id": 2,
                "name": "Alex",
                "available_hours": 20.0,
                "experience_level": "Junior",
                "status": "Active",
            },
            {
                "employee_id": 3,
                "name": "James",
                "available_hours": 30.0,
                "experience_level": "Mid",
                "status": "Inactive",
            },
        ]

        self.tasks = [
            {
                "task_id": 101,
                "title": "Design interface",
                "estimated_hours": 8.0,
                "deadline": self.deadline,
                "priority": "High",
                "difficulty": "Medium",
                "employee_id": 1,
                "status": "Active",
            },
            {
                "task_id": 102,
                "title": "Write documentation",
                "estimated_hours": 4.0,
                "deadline": self.deadline,
                "priority": "Medium",
                "difficulty": "Easy",
                "employee_id": None,
                "status": "Active",
            },
        ]

        self.workloads = {
            "total_employees": 2,
            "active_tasks": 2,
            "employees_with_conflicts": 0,
            "overdue_tasks": 0,
            "employees": [
                {
                    **self.employees[0],
                    "outstanding_hours": 8.0,
                    "this_week_hours": 0.0,
                    "next_week_hours": 8.0,
                    "later_hours": 0.0,
                    "deadline_conflicts": [],
                },
                {
                    **self.employees[1],
                    "outstanding_hours": 0.0,
                    "this_week_hours": 0.0,
                    "next_week_hours": 0.0,
                    "later_hours": 0.0,
                    "deadline_conflicts": [],
                },
            ],
            "upcoming_deadlines": deepcopy(self.tasks),
        }

        # Prevent all external API requests.
        self.mock_request = self.mock_api("api_request")
        self.mock_request.side_effect = AssertionError(
            "Unexpected external API request."
        )

        self.mock_get_employees = self.mock_api(
            "get_employees",
            side_effect=lambda: deepcopy(self.employees),
        )

        self.mock_get_tasks = self.mock_api(
            "get_tasks",
            side_effect=lambda: deepcopy(self.tasks),
        )

        self.mock_get_workloads = self.mock_api(
            "get_workloads",
            side_effect=lambda: deepcopy(self.workloads),
        )

        self.mock_create_employee = self.mock_api(
            "create_employee"
        )
        self.mock_update_employee = self.mock_api(
            "update_employee"
        )
        self.mock_create_task = self.mock_api(
            "create_task"
        )
        self.mock_update_task = self.mock_api(
            "update_task"
        )
        self.mock_generate = self.mock_api(
            "generate_recommendations"
        )
        self.mock_preview = self.mock_api(
            "preview_recommendation"
        )
        self.mock_evaluate = self.mock_api(
            "evaluate_recommendations"
        )
        self.mock_approve = self.mock_api(
            "approve_recommendations"
        )

        self.app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=15,
        )

    def mock_api(self, name, **kwargs):
        """Mock an API function for the duration of a test."""
        patcher = patch.object(api_client, name, **kwargs)
        mocked = patcher.start()
        self.addCleanup(patcher.stop)
        return mocked

    def run_app(self):
        """Run the interface and check for uncaught exceptions."""
        self.app.run()
        self.assertEqual(len(self.app.exception), 0)
        return self.app

    def assert_message(self, elements, expected):
        """Check that a displayed message contains expected text."""
        self.assertTrue(
            any(expected in element.value for element in elements),
            f"Expected message not found: {expected}",
        )

    # Dashboard and initial loading

    def test_initial_application_load(self):
        app = self.run_app()

        self.assertEqual(app.title[0].value, "TaskFlow AI")

        self.assertEqual(
            [tab.label for tab in app.tabs],
            ["Dashboard", "Employees", "Tasks"],
        )

        self.assertEqual(len(app.error), 0)

        self.assertEqual(
            len(app.session_state["employees"]), 3
        )
        self.assertEqual(
            len(app.session_state["tasks"]), 2
        )
        self.assertEqual(
            app.session_state["selected_recommendations"],
            [],
        )

    def test_dashboard_metrics(self):
        app = self.run_app()

        metrics = {
            metric.label: str(metric.value)
            for metric in app.metric
        }

        self.assertEqual(metrics["Total Employees"], "2")
        self.assertEqual(metrics["Active Tasks"], "2")
        self.assertEqual(
            metrics["Employees with Conflicts"], "0"
        )
        self.assertEqual(metrics["Overdue Tasks"], "0")
        self.assertEqual(metrics["Active Employees"], "2")
        self.assertEqual(metrics["Inactive Employees"], "1")

    def test_workload_table(self):
        app = self.run_app()

        table = app.dataframe[0].value

        self.assertEqual(len(table), 2)
        self.assertEqual(
            table["Employee"].tolist(),
            ["Sarah", "Alex"],
        )
        self.assertEqual(
            table["Assigned hrs"].tolist(),
            [8.0, 0.0],
        )

    def test_no_workload_conflicts(self):
        app = self.run_app()

        self.assert_message(
            app.success,
            "No deadline or capacity conflicts detected.",
        )
        self.assertEqual(len(app.warning), 0)

    def test_overdue_task_warning(self):
        self.workloads["employees"][0][
            "deadline_conflicts"
        ] = [
            {
                "type": "overdue",
                "task_title": "Design interface",
                "deadline": (
                    self.today - timedelta(days=1)
                ).isoformat(),
                "required_hours": 8.0,
            }
        ]

        self.workloads["overdue_tasks"] = 1
        self.workloads["employees_with_conflicts"] = 1

        app = self.run_app()

        self.assert_message(
            app.warning,
            "Sarah has an overdue task: Design interface",
        )

    def test_overdue_task_without_title(self):
        self.workloads["employees"][0][
            "deadline_conflicts"
        ] = [
            {
                "type": "overdue",
                "deadline": self.deadline,
                "required_hours": 8.0,
            }
        ]

        app = self.run_app()

        self.assert_message(app.warning, "Unnamed task")

    def test_capacity_warning(self):
        self.workloads["employees"][0][
            "deadline_conflicts"
        ] = [
            {
                "type": "capacity",
                "deadline": self.deadline,
                "required_hours": 12.0,
                "available_hours": 8.0,
                "shortfall_hours": 4.0,
            }
        ]

        app = self.run_app()

        self.assert_message(
            app.warning,
            "Sarah may not have enough time",
        )
        self.assert_message(app.warning, "4 hours short")

    def test_upcoming_deadlines_table(self):
        app = self.run_app()

        table = app.dataframe[1].value

        self.assertEqual(
            table["Task"].tolist(),
            ["Design interface", "Write documentation"],
        )
        self.assertEqual(
            table["Assigned To"].tolist(),
            ["Sarah", "Unassigned"],
        )

    def test_unknown_upcoming_task_assignee(self):
        self.workloads["upcoming_deadlines"][0][
            "employee_id"
        ] = 999

        app = self.run_app()

        table = app.dataframe[1].value

        self.assertEqual(
            table["Assigned To"].iloc[0],
            "Unknown",
        )

    def test_additional_upcoming_deadlines(self):
        for task_id in range(103, 107):
            self.workloads["upcoming_deadlines"].append({
                **self.tasks[0],
                "task_id": task_id,
                "title": f"Task {task_id}",
            })

        app = self.run_app()

        self.assertEqual(len(app.dataframe[1].value), 5)
        self.assertEqual(len(app.dataframe[2].value), 1)

        self.assertTrue(
            any(
                expander.label == "Show 1 remaining task"
                for expander in app.expander
            )
        )

    def test_empty_application(self):
        self.employees.clear()
        self.tasks.clear()

        self.workloads.update({
            "total_employees": 0,
            "active_tasks": 0,
            "employees": [],
            "upcoming_deadlines": [],
        })

        app = self.run_app()

        self.assert_message(app.info, "No active tasks.")
        self.assert_message(
            app.info,
            "No employees available to edit.",
        )
        self.assert_message(
            app.info,
            "No tasks available to edit.",
        )

    def test_initial_employee_loading_failure(self):
        self.mock_get_employees.side_effect = (
            requests.exceptions.ConnectionError(
                "Sensitive internal information"
            )
        )

        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not load employees:",
        )
        self.assertEqual(
            app.session_state["employees"], []
        )
        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )

    def test_initial_task_loading_failure(self):
        self.mock_get_tasks.side_effect = (
            requests.exceptions.ConnectionError(
                "Sensitive internal information"
            )
        )

        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not load tasks:",
        )
        self.assertEqual(
            app.session_state["tasks"], []
        )
        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )

    def test_cached_employees_preserved_on_failure(self):
        app = self.run_app()

        original = deepcopy(
            app.session_state["employees"]
        )

        self.mock_get_employees.side_effect = (
            requests.exceptions.ConnectionError()
        )

        app = self.run_app()

        self.assertEqual(
            app.session_state["employees"],
            original,
        )
        self.assert_message(
            app.error,
            "Could not load employees:",
        )

    def test_cached_tasks_preserved_on_failure(self):
        app = self.run_app()

        original = deepcopy(
            app.session_state["tasks"]
        )

        self.mock_get_tasks.side_effect = (
            requests.exceptions.ConnectionError()
        )

        app = self.run_app()

        self.assertEqual(
            app.session_state["tasks"],
            original,
        )
        self.assert_message(
            app.error,
            "Could not load tasks:",
        )

    def test_workload_loading_failure(self):
        self.mock_get_workloads.side_effect = (
            requests.exceptions.ConnectionError()
        )

        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not load workload data:",
        )
        self.assertEqual(len(app.metric), 0)


        # Employee management

    def test_filter_active_employees(self):
        app = self.run_app()

        employee_filter = next(
            widget for widget in app.selectbox
            if widget.label == "Filter Employees"
        )

        employee_filter.select("Active")
        app = self.run_app()

        table = app.tabs[1].dataframe[0].value

        self.assertEqual(
            table["Name"].tolist(),
            ["Sarah", "Alex"],
        )
        self.assertTrue(
            all(table["Status"] == "Active")
        )

    def test_filter_inactive_employees(self):
        app = self.run_app()

        employee_filter = next(
            widget for widget in app.selectbox
            if widget.label == "Filter Employees"
        )

        employee_filter.select("Inactive")
        app = self.run_app()

        table = app.tabs[1].dataframe[0].value

        self.assertEqual(
            table["Name"].tolist(),
            ["James"],
        )
        self.assertTrue(
            all(table["Status"] == "Inactive")
        )

    def test_add_employee_blank_name(self):
        app = self.run_app()

        form = app.tabs[1].expander[0]

        form.text_input[0].set_value("   ")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Enter an employee name.",
        )
        self.mock_create_employee.assert_not_called()

    def test_add_duplicate_employee(self):
        app = self.run_app()

        form = app.tabs[1].expander[0]

        form.text_input[0].set_value("  sArAh  ")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "That employee already exists.",
        )
        self.mock_create_employee.assert_not_called()

    def test_add_employee_success(self):
        def create_employee(data):
            employee = {
                "employee_id": 4,
                **data,
                "status": "Active",
            }
            self.employees.append(employee)
            return employee

        self.mock_create_employee.side_effect = (
            create_employee
        )

        app = self.run_app()

        form = app.tabs[1].expander[0]

        form.text_input[0].set_value("  Morgan  ")
        form.number_input[0].set_value(35.5)
        form.selectbox[0].select("Mid")
        form.button[0].click()

        app = self.run_app()

        self.mock_create_employee.assert_called_once_with({
            "name": "Morgan",
            "available_hours": 35.5,
            "experience_level": "Mid",
        })

        table = app.tabs[1].dataframe[0].value

        self.assertIn("Morgan", table["Name"].tolist())
        self.assertEqual(len(table), 4)

    def test_add_employee_api_failure(self):
        self.mock_create_employee.side_effect = (
            requests.exceptions.ConnectionError(
                "Sensitive internal information"
            )
        )

        app = self.run_app()

        form = app.tabs[1].expander[0]

        form.text_input[0].set_value("Morgan")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not add employee:",
        )
        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )
        self.assertEqual(len(self.employees), 3)

    def test_edit_employee_blank_name(self):
        app = self.run_app()

        form = app.tabs[1].expander[1]

        form.text_input[0].set_value("   ")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Please enter an employee name.",
        )
        self.mock_update_employee.assert_not_called()

    def test_edit_employee_success(self):
        def update_employee(employee_id, data):
            employee = next(
                employee for employee in self.employees
                if employee["employee_id"] == employee_id
            )
            employee.update(data)
            return employee

        self.mock_update_employee.side_effect = (
            update_employee
        )

        app = self.run_app()

        form = app.tabs[1].expander[1]

        form.text_input[0].set_value("  Sarah Updated  ")
        form.number_input[0].set_value(32.5)
        form.selectbox[1].select("Mid")
        form.selectbox[2].select("Inactive")
        form.button[0].click()

        app = self.run_app()

        self.mock_update_employee.assert_called_once_with(
            1,
            {
                "name": "Sarah Updated",
                "available_hours": 32.5,
                "experience_level": "Mid",
                "status": "Inactive",
            },
        )

        table = app.tabs[1].dataframe[0].value

        updated = table.loc[
            table["Employee ID"] == 1
        ].iloc[0]

        self.assertEqual(
            updated["Name"], "Sarah Updated"
        )
        self.assertEqual(
            updated["Available Hours"], 32.5
        )
        self.assertEqual(updated["Experience"], "Mid")
        self.assertEqual(updated["Status"], "Inactive")

    def test_edit_employee_api_failure(self):
        self.mock_update_employee.side_effect = (
            requests.exceptions.ConnectionError(
                "Sensitive internal information"
            )
        )

        app = self.run_app()

        form = app.tabs[1].expander[1]

        form.text_input[0].set_value("Sarah Updated")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not update employee:",
        )
        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )
        self.assertEqual(
            self.employees[0]["name"], "Sarah"
        )

    # Task management

    def test_add_task_blank_title(self):
        app = self.run_app()

        form = app.tabs[2].expander[1]

        form.text_input[0].set_value("   ")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Enter a task name.",
        )
        self.mock_create_task.assert_not_called()

    def test_add_task_zero_hours(self):
        app = self.run_app()

        form = app.tabs[2].expander[1]

        form.text_input[0].set_value("New task")
        form.number_input[0].set_value(0.0)
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Estimated hours must be greater than zero.",
        )
        self.mock_create_task.assert_not_called()

    def test_add_task_success(self):
        def create_task(data):
            task = {
                "task_id": 103,
                **data,
                "status": "Active",
            }
            self.tasks.append(task)
            return task

        self.mock_create_task.side_effect = create_task

        app = self.run_app()

        form = app.tabs[2].expander[1]

        form.text_input[0].set_value("  Review code  ")
        form.number_input[0].set_value(5.5)
        form.date_input[0].set_value(
            date.fromisoformat(self.deadline)
        )
        form.selectbox[0].select("High")
        form.selectbox[1].select("Medium")
        form.selectbox[2].select("1 - Sarah")
        form.button[0].click()

        app = self.run_app()

        self.mock_create_task.assert_called_once_with({
            "title": "Review code",
            "estimated_hours": 5.5,
            "deadline": self.deadline,
            "priority": "High",
            "difficulty": "Medium",
            "employee_id": 1,
        })

        table = app.tabs[2].dataframe[0].value

        added = table.loc[
            table["Task ID"] == 103
        ].iloc[0]

        self.assertEqual(added["Task"], "Review code")
        self.assertEqual(added["Hours"], 5.5)
        self.assertEqual(added["Assigned To"], "Sarah")
        self.assertEqual(added["Status"], "Active")

    def test_add_unassigned_task(self):
        self.mock_create_task.return_value = {
            "title": "Unassigned task"
        }

        app = self.run_app()

        form = app.tabs[2].expander[1]

        form.text_input[0].set_value("Unassigned task")
        form.selectbox[2].select("Unassigned")
        form.button[0].click()

        self.run_app()

        self.mock_create_task.assert_called_once()

        payload = self.mock_create_task.call_args.args[0]

        self.assertIsNone(payload["employee_id"])

    def test_add_task_api_failure(self):
        self.mock_create_task.side_effect = (
            requests.exceptions.ConnectionError(
                "Sensitive internal information"
            )
        )

        app = self.run_app()

        form = app.tabs[2].expander[1]

        form.text_input[0].set_value("New task")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not add task:",
        )
        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )
        self.assertEqual(len(self.tasks), 2)

    def test_edit_task_blank_title(self):
        app = self.run_app()

        form = app.tabs[2].expander[0]

        form.text_input[0].set_value("   ")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Please enter a task name.",
        )
        self.mock_update_task.assert_not_called()

    def test_edit_task_zero_hours(self):
        app = self.run_app()

        form = app.tabs[2].expander[0]

        form.number_input[0].set_value(0.0)
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Estimated hours must be greater than zero.",
        )
        self.mock_update_task.assert_not_called()

    def test_edit_task_success(self):
        def update_task(task_id, data):
            task = next(
                task for task in self.tasks
                if task["task_id"] == task_id
            )
            task.update(data)
            return task

        self.mock_update_task.side_effect = update_task

        app = self.run_app()

        form = app.tabs[2].expander[0]

        form.text_input[0].set_value(
            "  Updated interface design  "
        )
        form.number_input[0].set_value(6.5)
        form.date_input[0].set_value(
            date.fromisoformat(self.deadline)
        )
        form.selectbox[1].select("Medium")
        form.selectbox[2].select("Easy")
        form.selectbox[3].select("2 - Alex")
        form.selectbox[4].select("Completed")
        form.button[0].click()

        app = self.run_app()

        self.mock_update_task.assert_called_once_with(
            101,
            {
                "title": "Updated interface design",
                "estimated_hours": 6.5,
                "deadline": self.deadline,
                "priority": "Medium",
                "difficulty": "Easy",
                "status": "Completed",
                "employee_id": 2,
            },
        )

        table = app.tabs[2].dataframe[0].value

        updated = table.loc[
            table["Task ID"] == 101
        ].iloc[0]

        self.assertEqual(
            updated["Task"],
            "Updated interface design",
        )
        self.assertEqual(updated["Hours"], 6.5)
        self.assertEqual(updated["Assigned To"], "Alex")
        self.assertEqual(updated["Status"], "Completed")

    def test_edit_task_api_failure(self):
        self.mock_update_task.side_effect = (
            requests.exceptions.ConnectionError(
                "Sensitive internal information"
            )
        )

        app = self.run_app()

        form = app.tabs[2].expander[0]

        form.text_input[0].set_value("Updated task")
        form.button[0].click()

        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not update task:",
        )
        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )
        self.assertEqual(
            self.tasks[0]["title"],
            "Design interface",
        )

    def test_add_task_excludes_inactive_employees(self):
        app = self.run_app()

        form = app.tabs[2].expander[1]

        self.assertEqual(
            form.selectbox[2].options,
            ["Unassigned", "1 - Sarah", "2 - Alex"],
        )

    def test_edit_task_preserves_inactive_assignee(self):
        self.tasks[0]["employee_id"] = 3
        self.tasks[0]["status"] = "Completed"

        app = self.run_app()

        form = app.tabs[2].expander[0]

        self.assertIn(
            "3 - James",
            form.selectbox[3].options,
        )
        self.assertEqual(
            form.selectbox[3].value,
            "3 - James",
        )
        self.assertEqual(
            form.selectbox[4].value,
            "Completed",
        )

    def test_add_task_with_duplicate_employee_names(self):
        self.employees[1]["name"] = "Sarah"

        self.mock_create_task.return_value = {
            "title": "New task"
        }

        app = self.run_app()

        form = app.tabs[2].expander[1]

        self.assertEqual(
            form.selectbox[2].options,
            ["Unassigned", "1 - Sarah", "2 - Sarah"],
        )

        form.text_input[0].set_value("New task")
        form.selectbox[2].select("2 - Sarah")
        form.button[0].click()

        self.run_app()

        self.mock_create_task.assert_called_once()

        payload = self.mock_create_task.call_args.args[0]

        self.assertEqual(payload["employee_id"], 2)

    def test_edit_task_with_duplicate_employee_names(self):
        self.employees[1]["name"] = "Sarah"
        self.tasks[0]["employee_id"] = 2

        app = self.run_app()

        form = app.tabs[2].expander[0]

        self.assertEqual(
            form.selectbox[3].value,
            "2 - Sarah",
        )

        form.selectbox[3].select("1 - Sarah")
        form.button[0].click()

        self.run_app()

        self.mock_update_task.assert_called_once()

        task_id, payload = (
            self.mock_update_task.call_args.args
        )

        self.assertEqual(task_id, 101)
        self.assertEqual(payload["employee_id"], 1)

    def test_employee_named_unassigned(self):
        self.employees[1]["name"] = "Unassigned"

        self.mock_create_task.return_value = {
            "title": "New task"
        }

        app = self.run_app()

        form = app.tabs[2].expander[1]

        self.assertEqual(
            form.selectbox[2].options,
            ["Unassigned", "1 - Sarah", "2 - Unassigned"],
        )

        form.text_input[0].set_value("New task")
        form.selectbox[2].select("2 - Unassigned")
        form.button[0].click()

        self.run_app()

        self.mock_create_task.assert_called_once()

        payload = self.mock_create_task.call_args.args[0]

        self.assertEqual(payload["employee_id"], 2)

    # AI recommendation helpers

    def configure_recommendations(self):
        self.recommendation = {
            "task_id": 102,
            "employee_id": 2,
            "reason": "Alex has sufficient available capacity.",
            "valid": True,
            "errors": [],
            "warnings": [],
        }

        self.recommendation_payload = {
            "task_id": 102,
            "employee_id": 2,
            "reason": self.recommendation["reason"],
        }

        self.mock_generate.return_value = {
            "recommendations": [
                deepcopy(self.recommendation)
            ]
        }

        self.mock_preview.return_value = {
            **self.recommendation,
            "applied": False,
            "capacity_errors": {},
            "fairness_warnings": [],
        }

        self.mock_evaluate.return_value = {
            "recommendations": [
                deepcopy(self.recommendation)
            ],
            "capacity_errors": {},
            "fairness_warnings": [],
            "can_commit": True,
        }

        self.mock_approve.return_value = {
            "message": "Assignments approved successfully.",
            "updated_task_ids": [102],
        }

    def generate_ai(self):
        app = self.run_app()

        button = next(
            button for button in app.button
            if button.label == "Generate AI Recommendations"
        )

        button.click()
        return self.run_app()

    def select_recommendation(self, task_id=102):
        self.app.button(key=f"apply_{task_id}").click()
        return self.run_app()

    def test_generate_recommendations_success(self):
        self.configure_recommendations()

        app = self.generate_ai()

        self.mock_generate.assert_called_once_with()

        self.assertEqual(
            app.session_state["recommendations"],
            [self.recommendation],
        )

        self.assert_message(
            app.markdown,
            "Unassigned → Alex",
        )

        self.assert_message(
            app.caption,
            self.recommendation["reason"],
        )

        self.assert_message(
            app.markdown,
            "Initial validation passed",
        )

        self.assert_message(
            app.markdown,
            "No capacity or fairness issues",
        )

        self.assertFalse(
            app.button(key="apply_102").disabled
        )

        self.mock_preview.assert_called_with({
            "recommendation": self.recommendation_payload,
            "selected_recommendations": [],
        })

        self.mock_approve.assert_not_called()

    def test_generate_empty_recommendations(self):
        self.mock_generate.return_value = {
            "recommendations": []
        }

        app = self.generate_ai()

        self.assert_message(
            app.info,
            "No assignment recommendations were generated.",
        )

        self.assertEqual(
            app.session_state["recommendations"], []
        )

        self.mock_preview.assert_not_called()

    def test_generate_recommendations_failure(self):
        self.mock_generate.side_effect = (
            requests.exceptions.Timeout(
                "Sensitive internal information"
            )
        )

        app = self.generate_ai()

        self.assert_message(
            app.error,
            "Could not generate recommendations:",
        )

        self.assert_message(
            app.error,
            "The request timed out.",
        )

        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )

    def test_generation_clears_previous_selections(self):
        self.configure_recommendations()

        self.generate_ai()
        self.select_recommendation()

        app = self.generate_ai()

        self.assertEqual(
            app.session_state["selected_recommendations"],
            [],
        )

        self.mock_approve.assert_not_called()

    def test_recommendation_data_loading_failure(self):
        self.configure_recommendations()

        self.mock_get_employees.side_effect = [
            deepcopy(self.employees),
            deepcopy(self.employees),
            requests.exceptions.ConnectionError(),
        ]

        app = self.generate_ai()

        self.assert_message(
            app.error,
            "Could not load recommendation data:",
        )

        self.mock_preview.assert_not_called()

    def test_recommendation_missing_task(self):
        self.configure_recommendations()

        self.mock_generate.return_value[
            "recommendations"
        ][0]["task_id"] = 999

        app = self.generate_ai()

        self.assert_message(
            app.error,
            "Could not find the task or employee.",
        )

        self.mock_preview.assert_not_called()

    def test_recommendation_missing_employee(self):
        self.configure_recommendations()

        self.mock_generate.return_value[
            "recommendations"
        ][0]["employee_id"] = 999

        app = self.generate_ai()

        self.assert_message(
            app.error,
            "Could not find the task or employee.",
        )

        self.mock_preview.assert_not_called()

    def test_recommendation_existing_assignee(self):
        self.configure_recommendations()

        self.tasks[1]["employee_id"] = 1

        app = self.generate_ai()

        self.assert_message(
            app.markdown,
            "Sarah → Alex",
        )

    def test_recommendation_unknown_current_assignee(self):
        self.configure_recommendations()

        self.tasks[1]["employee_id"] = 999

        app = self.generate_ai()

        self.assert_message(
            app.markdown,
            "Unknown → Alex",
        )

    def test_invalid_recommendation_disables_apply(self):
        self.configure_recommendations()

        recommendation = self.mock_generate.return_value[
            "recommendations"
        ][0]

        recommendation["valid"] = False
        recommendation["errors"] = [
            "Junior employees cannot receive hard tasks."
        ]

        self.mock_preview.return_value["valid"] = False

        app = self.generate_ai()

        self.assert_message(
            app.markdown,
            "Junior employees cannot receive hard tasks.",
        )

        self.assertTrue(
            app.button(key="apply_102").disabled
        )

        self.mock_approve.assert_not_called()

    def test_recommendation_experience_warning(self):
        self.configure_recommendations()

        self.mock_generate.return_value[
            "recommendations"
        ][0]["warnings"] = [
            "Experience level may be insufficient."
        ]

        app = self.generate_ai()

        self.assert_message(
            app.markdown,
            "Experience level may be insufficient.",
        )

        self.assertFalse(
            app.button(key="apply_102").disabled
        )

    def test_recommendation_preview_failure(self):
        self.configure_recommendations()

        self.mock_preview.side_effect = (
            requests.exceptions.ConnectionError()
        )

        app = self.generate_ai()

        self.assert_message(
            app.error,
            "Could not calculate assignment impact "
            "for Write documentation.",
        )

        self.mock_approve.assert_not_called()

    def test_preview_capacity_conflict_allows_selection(self):
        self.configure_recommendations()

        self.mock_preview.return_value[
            "capacity_errors"
        ] = {
            "2": ["Proposed assignment worsens capacity."]
        }

        app = self.generate_ai()

        self.assert_message(
            app.markdown,
            "Proposed assignment worsens capacity.",
        )

        # Temporary selections may contain capacity conflicts.
        self.assertFalse(
            app.button(key="apply_102").disabled
        )

    def test_preview_compacts_fairness_warnings(self):
        self.configure_recommendations()

        self.mock_preview.return_value[
            "fairness_warnings"
        ] = [
            "High-priority task distribution worsens.",
            "High-priority hours distribution worsens.",
            "Difficult task distribution worsens.",
            "Difficult task hours distribution worsens.",
            "Weekly utilization becomes less balanced.",
        ]

        app = self.generate_ai()

        messages = [
            element.value for element in app.markdown
        ]

        self.assertEqual(
            sum(
                "High-priority workload distribution "
                "becomes less balanced." in message
                for message in messages
            ),
            1,
        )

        self.assertEqual(
            sum(
                "Difficult-task workload distribution "
                "becomes less balanced." in message
                for message in messages
            ),
            1,
        )

        self.assert_message(
            app.markdown,
            "Weekly utilization becomes less balanced.",
        )

        self.assertFalse(
            app.button(key="apply_102").disabled
        )

    def test_apply_recommendation(self):
        self.configure_recommendations()

        self.generate_ai()
        app = self.select_recommendation()

        self.assertEqual(
            app.session_state["selected_recommendations"],
            [self.recommendation_payload],
        )

        self.assert_message(
            app.markdown,
            "Selected Changes",
        )

        self.assert_message(
            app.markdown,
            "Selected changes are ready for approval.",
        )

        self.assert_message(
            app.caption,
            "No database changes have been saved.",
        )

        self.mock_evaluate.assert_called_with({
            "selected_recommendations": [
                self.recommendation_payload
            ]
        })

        self.assertFalse(
            app.button(key="approve_selected").disabled
        )

        self.mock_approve.assert_not_called()

    def test_undo_recommendation(self):
        self.configure_recommendations()

        self.generate_ai()
        self.select_recommendation()

        self.app.button(key="undo_102").click()
        app = self.run_app()

        self.assertEqual(
            app.session_state["selected_recommendations"],
            [],
        )

        self.assertFalse(
            app.button(key="apply_102").disabled
        )

        self.assertFalse(
            any(
                button.key == "approve_selected"
                for button in app.button
            )
        )

        self.mock_approve.assert_not_called()

    def test_combined_capacity_conflict_blocks_approval(self):
        self.configure_recommendations()

        self.mock_evaluate.return_value.update({
            "capacity_errors": {
                "2": ["Insufficient capacity."]
            },
            "can_commit": False,
        })

        self.generate_ai()
        app = self.select_recommendation()

        self.assert_message(
            app.caption,
            "Insufficient capacity.",
        )

        self.assert_message(
            app.markdown,
            "Selected changes cannot be approved",
        )

        self.assertTrue(
            app.button(key="approve_selected").disabled
        )

        self.mock_approve.assert_not_called()

    def test_combined_fairness_warning_allows_approval(self):
        self.configure_recommendations()

        self.mock_evaluate.return_value[
            "fairness_warnings"
        ] = [
            "High-priority task distribution worsens.",
            "High-priority hours distribution worsens.",
        ]

        self.generate_ai()
        app = self.select_recommendation()

        self.assert_message(
            app.caption,
            "High-priority workload distribution "
            "becomes less balanced.",
        )

        self.assertTrue(
            any(
                "1 fairness warning" in expander.label
                for expander in app.expander
            )
        )

        self.assertFalse(
            app.button(key="approve_selected").disabled
        )

    def test_combined_evaluation_failure(self):
        self.configure_recommendations()

        self.mock_evaluate.side_effect = (
            requests.exceptions.ConnectionError()
        )

        self.generate_ai()
        app = self.select_recommendation()

        self.assert_message(
            app.error,
            "Could not evaluate selected changes:",
        )

        self.assertTrue(
            app.button(key="approve_selected").disabled
        )

        self.mock_approve.assert_not_called()    

    def test_approve_selected_changes_success(self):
        self.configure_recommendations()

        def approve(data):
            for recommendation in data[
                "selected_recommendations"
            ]:
                task = next(
                    task for task in self.tasks
                    if task["task_id"]
                    == recommendation["task_id"]
                )
                task["employee_id"] = (
                    recommendation["employee_id"]
                )

            return {
                "message": "Assignments approved successfully.",
                "updated_task_ids": [102],
            }

        self.mock_approve.side_effect = approve

        self.generate_ai()
        self.select_recommendation()

        # Applying a recommendation must not persist it.
        self.assertIsNone(self.tasks[1]["employee_id"])

        self.app.button(key="approve_selected").click()
        app = self.run_app()

        self.mock_approve.assert_called_once_with({
            "selected_recommendations": [
                self.recommendation_payload
            ]
        })

        self.assertEqual(
            app.session_state["selected_recommendations"],
            [],
        )

        self.assertEqual(
            app.session_state["recommendations"],
            [],
        )

        table = app.tabs[2].dataframe[0].value

        updated = table.loc[
            table["Task ID"] == 102
        ].iloc[0]

        self.assertEqual(
            updated["Assigned To"],
            "Alex",
        )

    def test_approve_selected_changes_failure(self):
        self.configure_recommendations()

        self.mock_approve.side_effect = (
            requests.exceptions.ConnectionError(
                "Sensitive internal information"
            )
        )

        self.generate_ai()
        self.select_recommendation()

        self.app.button(key="approve_selected").click()
        app = self.run_app()

        self.assert_message(
            app.error,
            "Could not approve changes:",
        )

        self.assertFalse(
            any(
                "Sensitive" in error.value
                for error in app.error
            )
        )

        self.assertEqual(
            app.session_state["selected_recommendations"],
            [self.recommendation_payload],
        )

        self.assertIsNone(self.tasks[1]["employee_id"])       

if __name__ == "__main__":
    unittest.main()