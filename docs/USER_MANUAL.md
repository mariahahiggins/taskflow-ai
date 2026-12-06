# TaskFlow AI User Manual

TaskFlow AI helps a manager maintain employee and task records, review workload and deadline warnings, and select AI-assisted assignment changes for approval.

## 1. Open and close the application

Complete the [Installation Guide](INSTALLATION_GUIDE.md) first. The automatic setup requires Python 3.12.

Start the application from the project root:

| System | Command |
| --- | --- |
| macOS or Linux | `python3.12 run.py` |
| Windows PowerShell | `py -3.12 run.py` |

The launcher starts both services and attempts to open http://127.0.0.1:8501. Open that address manually if the browser does not open.

The three main tabs are **Dashboard**, **Employees**, and **Tasks**. Employee, task, and workload views work without a Gemini key. AI recommendation generation requires a key configured in `backend/.env` and an internet connection.

Keep the launcher terminal open while using the app. To stop both services, press **Ctrl+C** in that terminal.

## 2. Add and manage employees

### Add an employee

1. Open **Employees**.
2. Expand **Add Employee**.
3. Complete the fields below.
4. Select **Save Employee**.
5. Confirm that the employee appears in the table.

| Field | What to enter |
| --- | --- |
| Employee Name | A nonblank name of at most 100 characters; the add form rejects an existing name without regard to letter case |
| Available Hours per Week | A number from 0 through 168 |
| Experience Level | `Junior`, `Mid`, or `Senior` |

The API creates the employee ID and initializes the employee as **Active**.

![Add Employee form](images/user_manual/employee-create.png)

*Creating a new employee record.*

### Edit an employee

1. On **Employees**, expand **Edit Existing Employees**.
2. Use **Choose an employee** to select the record by its ID and name.
3. Update **Employee Name**, **Available Hours per Week**, **Experience Level**, or **Status**.
4. Select **Save Changes**.
5. Confirm the updated values in the employee table.

The editable status choices are **Active** and **Inactive**.

![Edit Existing Employees form](images/user_manual/employee-edit.png)

*Updating an existing employee record.*

### Filter, deactivate, or reactivate employees

Use **Filter Employees** to display **All**, **Active**, or **Inactive** records. The counters above the table show active and inactive employee totals separately.

To deactivate or reactivate someone, open their edit form, select the appropriate **Status**, and save. Inactive employees are excluded from new-assignment choices and AI recommendation eligibility.

Deactivation also changes that employee's Active tasks to Unassigned. Completed tasks retain their recorded employee for history. Review the task table afterward and reassign active work as needed. Reactivating an employee does not automatically restore assignments removed by deactivation.

The Dashboard's **Total Employees** metric counts active employees, while the Employees tab can display both active and inactive records.

## 3. Create and manage tasks

### Add a task

1. Open **Tasks**.
2. Expand **Add Task**.
3. Complete the fields below.
4. Choose **Unassigned** or an active employee under **Assign Employee**.
5. Select **Save Task**.
6. Confirm the new task in the task table and review the Dashboard.

| Field | What to enter |
| --- | --- |
| Task Name | A nonblank title of at most 200 characters |
| Estimated Hours | Greater than 0 and at most 8760 |
| Due Date | Today or a future date in the add form; its initial value is one week ahead |
| Priority | `Low`, `Medium`, or `High` |
| Difficulty | `Easy`, `Medium`, or `Hard` |
| Assign Employee | `Unassigned` or an active employee |

New tasks are **Active**. The add form has no completion-status selector.

Employees are displayed by their ID and name in the assignment dropdown. This allows managers to distinguish between employees with identical names.

![Add Task form](images/user_manual/task-create.png)

*Creating a new task and selecting an employee assignment.*

### Edit or manually assign a task

1. On **Tasks**, expand **Edit Existing Tasks**.
2. Use **Choose a task** to select its ID and title.
3. Update the title, hours, due date, priority, or difficulty as needed.
4. Use **Assigned To** to choose an employee or **Unassigned**.
5. Review **Status** and select **Save Changes**.
6. Confirm the saved record in the table and review updated workload warnings.

The task-edit form can preserve an existing past deadline, allowing overdue work to remain visible. The backend API still checks the submitted values and can reject an invalid update.

Manual assignments are saved directly and do not go through the AI recommendation approval process. Review employee experience, workload, and deadline warnings when assigning tasks manually.

![Edit Existing Tasks form](images/user_manual/task-edit.png)

*Updating an existing task and its employee assignment.*

### Complete a task

1. Open the task's edit form.
2. Set **Status** to **Completed**.
3. Select **Save Changes**.
4. Confirm the status in the task table.

Completed tasks remain visible in task records but are excluded from active workload calculations and AI recommendation eligibility. The edit form also offers **Active** for a task that needs to return to active work.

If a Completed task retains an inactive employee, its history can remain unchanged while it stays Completed. Before returning it to Active, choose an Active employee or Unassigned; the backend rejects reopening it with the inactive assignee.

Employee and task form saves are submitted immediately to the backend. The **Undo** control described below applies to temporary AI selections.

## 4. Read the Dashboard

The Dashboard begins with **Employee Workload Overview**.

| Display | Meaning |
| --- | --- |
| Total Employees | Number of active employees in the team workload summary |
| Active Tasks | Active work counted for active employees plus unassigned active tasks |
| Employees with Conflicts | Number of active employees with at least one deadline or capacity conflict |
| Overdue Tasks | Number of active tasks whose original deadline is before today |
| Available hrs/wk | The employee's weekly availability |
| Assigned hrs | Estimated hours of active tasks assigned to that employee |
| This week | Active task hours overdue or due through the current Sunday |
| Next week | Active task hours due the following Monday through Sunday |
| Later | Active task hours due after the following Sunday |

Weekly availability is spread evenly across five Monday-Friday working days. Capacity calculations count both the starting date and deadline, excluding weekends. Keep task estimates current as remaining work changes.

### Workload warnings

**Workload Warnings** shows overdue assigned tasks and capacity shortfalls. A capacity message identifies the deadline, required hours, available hours, and shortage.

Unassigned overdue tasks are included in the **Overdue Tasks** metric and the **Upcoming Task Deadlines** table.

Overdue tasks retain their original displayed deadline. For capacity planning, the application moves their effective deadline to the next Friday on or after today; on a weekend this is the following Friday. Unfinished overdue work continues contributing to later cumulative demand.

When no conflicts are returned, the app displays **No deadline or capacity conflicts detected.**

### Upcoming task deadlines

**Upcoming Task Deadlines** lists active tasks from earliest to latest original deadline. It includes overdue and unassigned active tasks. The first five rows appear directly. When more than five tasks exist, expand the remaining tasks using the control that displays the number of additional tasks.

![Dashboard workload overview, warnings, and upcoming deadlines](images/user_manual/dashboard.png)

*Reviewing employee workloads, deadline conflicts, and upcoming tasks.*

## 5. Generate and review AI recommendations

### Generate suggestions

1. Confirm that sample employees and tasks are saved and that Gemini is configured.
2. Open **Dashboard** and find **AI Task Recommendations**.
3. Select **Generate AI Recommendations**.
4. Wait for the request to finish, then review each recommendation card.

Each card shows the task, estimated hours, priority, difficulty, due date, current employee, proposed employee, and reason. **Assignment Impact** displays initial errors or warnings and any available capacity or fairness feedback.

An empty result is possible. The app displays **No assignment recommendations were generated.** A successful new generation clears the previous temporary selection, so review the new batch before approving anything.

AI generation sends employee, task, workload, and fairness information to Gemini. Use sample records for demonstrations. A reason explains a suggestion; the backend's validation and the manager's review determine whether it can be approved.

![AI recommendation cards and Assignment Impact](images/user_manual/recommendations.png)

*Reviewing AI-generated assignment recommendations and their individual impact.*

### Understand errors and warnings

| Result | Effect on assignment approval |
| --- | --- |
| Missing or inactive employee | Blocks the recommendation |
| Missing or completed task | Blocks the recommendation |
| Duplicate task in a selected batch | Blocks the affected recommendations |
| Junior employee assigned a Hard task | Blocks the recommendation |
| Junior employee assigned a Medium task | Experience warning |
| Mid employee assigned a Hard task | Experience warning |
| Batch worsens an employee's deadline-capacity shortfall | Blocks final approval |
| Fairness metrics become less balanced | Advisory warning |

The backend compares capacity before and after a proposal. An existing shortfall that is not worsened does not automatically block the batch. Experience and fairness warnings are advisory and should still be reviewed by the manager.

The AI recommendation cards propose a specific employee. To choose a different employee manually, use the task-editing workflow.

### Understand fairness warnings

TaskFlow AI evaluates how proposed assignments affect the distribution of work across active employees.

Fairness checks consider:

- Employee workload relative to available hours over the next one and two weeks.
- The number and estimated hours of high-priority tasks assigned to each employee.
- The number and estimated hours of Hard tasks assigned to each employee.

A fairness warning indicates that a proposed assignment makes one or more of these measures less balanced.

Fairness warnings do not prevent approval. Managers should consider these warnings alongside employee experience, availability, task requirements, and other relevant circumstances.

Fairness calculations evaluate current workload distribution rather than historical assignment patterns.

## 6. Select, undo, and approve changes

### Apply a temporary selection

1. Review the task, proposed employee, reason, and **Assignment Impact**.
2. Select **Apply** on a recommendation that passed initial validation.
3. Confirm its **Selected** label and its entry under **Selected Changes**.

Apply adds a temporary selection. It does not save an assignment. An initially valid recommendation can still contribute to a blocking capacity conflict when the full selection is evaluated.

The application updates the assignment impact of unselected recommendations as selections are added or removed. Selected recommendations are evaluated together under **Selected Changes**.

### Undo a temporary selection

Select **Undo** on a selected recommendation. The app removes it from the selection and reevaluates the remaining selected changes. Saved task assignments are unaffected by removing a temporary selection.

![Selected recommendation and Selected Changes summary](images/user_manual/selected-changes.png)

*Reviewing temporarily selected recommendations and their combined impact.*

### Approve the selected batch

1. Review every task and proposed employee under **Selected Changes**.
2. Expand any blocking-capacity or fairness-warning details.
3. Resolve blocking issues, using **Undo** to remove selections where appropriate.
4. Confirm that the app displays **Selected changes are ready for approval.**
5. Select **Approve Selected Changes** when the button is enabled.
6. Open **Tasks** and confirm the saved **Assigned To** values.
7. Review the Dashboard and refresh to confirm the expected state.

The approval button is disabled when the selected changes cannot be approved or their evaluation fails.

When the manager approves the selected changes, the application revalidates the assignments against current employee and task records. All approved changes are saved together. If validation or saving fails, none of the selected assignment changes are saved.

Approved AI assignment changes are recorded in an audit log.

After a successful approval response, the frontend clears temporary selections and the old recommendation list and reloads data.

![Assignment approval controls](images/user_manual/approval.png)

*Reviewing selected changes that are ready for final approval.*

![Updated Dashboard after assignment approval](images/user_manual/approval-2.png)

*Updated employee workloads and task assignments after successful approval.*

## 7. Handle common problems

| Situation | Action |
| --- | --- |
| Employee or task cannot be saved | Check required names, numeric limits, and displayed validation feedback. Correct the values and save again. |
| Duplicate employee name in the add form | Use a distinct name; the form compares existing names without regard to case. |
| Employee is absent from assignment choices | Check their employee status. New-assignment choices list active employees. |
| No tasks or employees are available to edit | Create the required records first, or verify that the backend data loaded. |
| Employee, task, or workload loading error | Confirm that the launcher and backend are running. Reconnect and refresh before relying on the displayed tables. |
| Gemini API key is not configured | Set `GEMINI_API_KEY` in `backend/.env`, save it, and restart the application. |
| Gemini request times out or fails | Review the displayed error and retry after checking connectivity and configuration. Confirm saved task records before taking further action. |
| No recommendations are generated | Confirm that active employees and active tasks exist. The model can also return an empty batch when no proposed improvement is retained. |
| Apply is disabled | Review the recommendation's initial validation errors. Correct the underlying data or generate a new batch. |
| Approval is disabled after Apply | Review the full Selected Changes evaluation and remove or revise proposals contributing to blocking issues. |
| Approval returns an error | Refresh current records and reevaluate or regenerate recommendations before retrying. |

![Employee availability validation error](images/user_manual/invalid-hours.png)

*Example of validation feedback when invalid employee availability is entered.*

## Related documentation

- [README](../README.md)
- [Installation Guide](INSTALLATION_GUIDE.md)
- [API endpoint reference](API_ENDPOINT_REFERENCE.md)
- [Testing Guide](TESTING_GUIDE.md)
- [CI/CD Guide](CI_CD_GUIDE.md)
- [End-to-End Testing Report](reports/END_TO_END_TESTING_REPORT.pdf)
