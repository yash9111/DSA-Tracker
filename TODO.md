# DSA Tracker - TODO

- [x] Inspect current code for review logic and DB schema correctness
- [ ] Plan changes to DB model: next_review_at/last_reviewed_at; remove reliance on updated_at
- [x] Add repository functions: add_problem, list_for_review, list_all, delete_problem, mark_reviewed
- [x] Improve CLI: input validation, new menu options, remove “pass” stubs, better formatted output

- [ ] Update init_db to create/upgrade schema safely (add new columns if missing)
- [x] Add lightweight features: stats (due today/overdue), search by name/url (basic) (optional tags/categories)
- [x] Run quick manual test: add problem, mark reviewed, confirm due scheduling changes

- [x] Ensure project runs via `python main.py` with existing config.ini



