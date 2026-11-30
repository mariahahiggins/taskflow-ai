from datetime import date, timedelta

from backend.database import (
    add_employee,
    add_task,
    get_employees,
    get_tasks,
    get_connection,
)


def seed_database():
    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        # Avoid inserting data into a populated database
        if (
            get_employees(connection=connection)
            or get_tasks(connection=connection)
        ):
            print("Database already contains data. Seeding skipped.")
            return

        today = date.today()

        # Create sample employees and save their IDs
        sarah_id = add_employee(
            "Sarah", 40, "Senior",
            connection=connection
        )

        james_id = add_employee(
            "James", 30, "Mid",
            connection=connection
        )

        alex_id = add_employee(
            "Alex", 20, "Junior",
            connection=connection
        )

        # Create sample tasks with relative deadlines
        add_task(
            "Prepare project report", 12,
            (today + timedelta(days=3)).isoformat(),
            "High", "Medium", sarah_id,
            connection=connection
        )

        add_task(
            "Review documentation", 6,
            (today + timedelta(days=3)).isoformat(),
            "Medium", "Easy", sarah_id,
            connection=connection
        )

        add_task(
            "Update database", 15,
            (today - timedelta(days=3)).isoformat(),
            "High", "Hard", james_id,
            connection=connection
        )

        add_task(
            "Test application", 8,
            (today + timedelta(days=1)).isoformat(),
            "Medium", "Medium", james_id,
            connection=connection
        )

        add_task(
            "Organize project files", 5,
            (today + timedelta(days=7)).isoformat(),
            "Low", "Easy", alex_id,
            connection=connection
        )

        add_task(
            "Design new feature", 10,
            (today + timedelta(days=14)).isoformat(),
            "High", "Hard",
            connection=connection
        )

    print("Sample employees and tasks added successfully!")


if __name__ == "__main__":
    seed_database()