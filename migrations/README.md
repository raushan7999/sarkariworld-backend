# Migrations

The API runs on MySQL 8.4. `mysql/0000_initial_schema.sql` is the schema for the
tables it reads and writes (`Article`, `User`, `Bookmark`, `WebUrl`).

| File | What it does |
| --- | --- |
| `mysql/0001_portal_redesign.sql` | Job facts on `Article`, `Bookmark.stage`, and the `SiteSetting`, `Sponsor`, `ArticleReport` and `Notification` tables. Additive. |
| `mysql/0002_backfill_job_facts.sql` | Fills the job facts of 125 older articles, empty fields only. Safe to run twice. |

Apply them in order, before deploying the API build that needs them.

There is no migration runner. Put each schema change in a new numbered file in
`mysql/`, for example `mysql/0001_add_column.sql`, and back up the database with
`mysqldump` before applying it to production.
