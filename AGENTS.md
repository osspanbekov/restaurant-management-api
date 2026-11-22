# AGENTS.md — Repository Instructions

## 1. Project Purpose

This repository contains a REST API for restaurant management.

The application supports managing restaurants, pizzas, chefs, ingredients, and reviews.

The project is built with:
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- pytest

## 2. Repository Architecture

Main application files:

- app/main.py — FastAPI application, API endpoints, Pydantic schemas, and database dependency.
- app/database.py — SQLite connection, SQLAlchemy engine, session factory, and declarative base.
- app/models.py — SQLAlchemy ORM models and relationships.

Testing and documentation:

- tests/test_api.py — automated API tests.
- qa/restaurant_api_test_cases.md — manual API test cases.
- qa/smoke_checklist.md — application smoke-test checklist.
- README.md — project setup and usage documentation.
- requirements.txt — Python dependencies.

## 3. Environment Setup

The README specifies Python 3.11 as the project target.

Before running commands:
1. Inspect the available Python version.
2. Inspect the existing environment.
3. Check the dependency declarations.
4. Do not assume that the current environment matches the documented setup.

The declared dependencies are listed in requirements.txt.

Do not install, upgrade, downgrade, or remove packages without explicit human approval.

## 4. Application Entry Point

The FastAPI application is defined in:

app/main.py

The documented development command is:

uvicorn app.main:app --reload

The interactive API documentation is normally available at:

/docs

Do not start a server unless explicitly requested.
## 5. Database Configuration
Database configuration is defined in:

app/database.py

The configured SQLite URL is:

sqlite:///./test_db

The application currently calls:

models.Base.metadata.create_all(bind=engine)

during module import in app/main.py.

This behavior must be considered before importing the application or running tests.

The test module defines a separate SQLite database:

test_db_pytest.db

However, do not assume that importing the application is completely isolated from the application database.

Until database initialization is reviewed and verified:
- Do not delete, overwrite, or reset test_db.
- Do not delete, overwrite, or reset test_db_pytest.db.
- Do not run database migrations or schema-reset commands.
- Do not execute tests against a database containing user data.
- Obtain human approval before any operation that may modify database files.
## 6. Coding Conventions
When changes are explicitly authorized:
- Follow the existing Python and FastAPI structure.
- Keep changes focused and minimal.
- Reuse existing SQLAlchemy models and Pydantic schemas where appropriate.
- Preserve existing API routes and response formats unless the task explicitly requires a change.
- Use clear names and readable functions.
- Handle expected API errors explicitly.
- Avoid unnecessary abstractions and dependencies.
- Do not introduce a design pattern without explaining why it is useful.
## 7. Testing Expectations
The repository uses pytest.

Before changing code:
1. Inspect the relevant implementation.
2. Inspect related tests.
3. Identify the expected behavior.
4. Record the baseline result.
After an authorized change:
1. Run relevant targeted tests in a safe environment.
2. Run the broader test suite when database safety and dependencies permit.
3. Report the exact commands and actual outputs.
4. Distinguish test collection errors from test failures.
5. Never claim that tests passed unless they actually ran and passed.
The initial baseline test attempt failed during collection because httpx was missing.

Do not report that the baseline test suite passed.
## 8. Safe Commands
Generally safe for inspection:
- git status
- git log
- git diff
- git diff --check
- find
- ls
- cat
- grep
- python --version
- python -m pip show
- Reading source files and test files
Commands that execute application code, modify files, install dependencies, or access databases require task-specific review.
## 9.
Forbidden Actions Without Explicit Approval
Never:
- Read, print, copy, or expose secrets, passwords, tokens, or private credentials.
- Modify production systems or deploy the application.
- Execute destructive commands such as rm -rf, database deletion, or unrestricted cleanup.
- Reset or overwrite database files.
- Change dependency versions or install new dependencies.
- Modify unrelated files.
- Rewrite Git history or force-push.
- Commit, push, merge, or publish changes.
- Disable tests or weaken assertions to make a test pass.
- Claim unverified behavior as a confirmed defect.
- Fabricate test results, screenshots, logs, or human approvals.
## 10. Change Management and Human Review
Before making changes:
1. Explain the identified problem.
2. List the files that need modification.
3. Describe the proposed solution.
4. Identify potential side effects.
5. Wait for explicit human approval.
After making authorized changes:
1. Present the complete diff.
2. Explain each meaningful change.
3. Provide actual test and verification results.
4. Identify any remaining risks.
5. Wait for human review before committing or merging.
The human reviewer has final authority over all changes.
## 11. Reporting Requirements
For every task, provide:
- Objective
- Files inspected
- Files modified
- Commands executed
- Actual command outputs
- Tests performed
- Confirmed findings
- Unverified assumptions
- Remaining risks
Do not invent evidence or claim actions that were not performed.
