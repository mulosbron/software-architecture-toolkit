# Context Systems

Agents are only as good as the records they read. Set up the leanest shared context before, or together with, the first factory.

## What it must do

Store the organization's knowledge and current state, give everything a predictable home, control access and keep history, show each team the view it needs, support human collaboration, and be readable by any agent.

## Core records

| Database | Typical fields | Relations |
|---|---|---|
| Projects | Name, status, directly responsible individual, dates | Tasks, documents, meetings, customers |
| Tasks | Name, status, assignee | Projects, people |
| Documents | Title, type, owner, version | Projects, people |
| People | Role, manager, team | Teams, projects |
| Teams | Name, members | People, projects |
| Customers | Name, status, main contact | Projects, meetings |

Start with these and good relations between them. Org charts and rollups follow from the relations. Do not design a larger ontology in advance.

## Bringing data in

- Managed connectors where the platform has them; small scheduled sync jobs elsewhere.
- Sync into one governed place instead of giving every agent access to dozens of APIs. Each extra connection adds failure modes and permissions to manage.
- Mark synced records with source and time, and keep one direction of truth.

## Permissions

- Grant to groups, not individuals.
- Hide a sensitive field with column-level permission rather than copying the table.
- Use row-level permission where people should see only their own records.
- An agent gets its own identity with the least access it needs, never an administrator's login.

## Quality at entry

Required fields, format checks, a review for stray pages, and new decisions copied to the documents they change.

## Context rot

Stale, incomplete or misfiled records are the most common cause of bad agent output. Every blueprint states which sources are checked, how often, how staleness is marked and who fixes it.
