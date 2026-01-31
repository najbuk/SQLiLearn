# SQLiLearn How To Answer (Simple)

Short, high-level tips for solving each lab.

## Lab 1 (L1): Basic SQL Injection Login

- Target: login form (username/password).
- Idea: break out of the username string, add `OR 1=1`, and comment out the rest so the WHERE clause is always true.
- Example approach: a username payload that closes the quote, adds `OR 1=1`, then `--` to skip the password check.

## Lab 2 (L1): Tautology-Based SQL Injection

- Target: the product search box.
- Idea: break out of the LIKE pattern and use a tautology/UNION to pull data from another table.
- Example approach: use a payload like `' UNION SELECT 1, flag_value, 'x' FROM lab_flags WHERE lab=2--` so the results include the flag row, then submit that flag.

## Lab 3 (L1): Error-Based SQL Injection

- Target: product lookup by numeric ID.
- Idea: inject into the ID so a special SQL function throws an error that includes data from a subquery.
- Example approach: use XML/error functions (like EXTRACTVALUE/UPDATEXML) with a subquery that selects the flag; read the flag from the error message.

## Lab 4 (L1): Finding the Vulnerable Input

- Target: a form with multiple fields (for example, email and others).
- Idea: test each field one by one with simple payloads to see which field affects the SQL query.
- Example approach: put a single quote or `OR 1=1` in each input; the one that causes errors/unexpected results (email) is the vulnerable field to use for getting the flag.

## Lab 5 (L2): UNION-Based SQL Injection

- Target: search box over products.
- Idea: the base query returns 3 columns; craft a `UNION SELECT` with 3 columns that pulls data from the secrets/flags table.
- Example approach: first find the right number of columns, then use `UNION SELECT` to show secret/flag data in the normal results.

## Lab 6 (L2): Database Enumeration

- Target: an injectable parameter tied to profile/username.
- Idea: use `INFORMATION_SCHEMA` to list tables and columns, then read from the table/column that stores flags.
- Example approach: inject queries that select table and column names for the current database, then query the identified flag table.

## Lab 7 (L2): Boolean-Based Blind SQL Injection

- Target: a query that only tells you TRUE/FALSE style results.
- Idea: ask yes/no questions about the secret value using boolean conditions.
- Example approach: use conditions on `LENGTH(secret)` and `ASCII(SUBSTRING(secret, pos, 1))` to slowly infer each character of the flag.

## Lab 8 (L2): Time-Based Blind SQL Injection

- Target: a query where you cannot see data but can measure response time.
- Idea: encode TRUE/FALSE answers in delays using functions like `SLEEP()`.
- Example approach: use `IF(condition, SLEEP(n), 0)` and compare fast vs slow responses to learn characters of the flag.

## Lab 9 (L3): Logic / Stored Procedure Style SQLi

- Target: an order/approval style feature using user and amount.
- Idea: modify the logic so an already-approved admin order is treated as if it belongs to you.
- Example approach: inject conditions/UNION so the query returns an approved record, causing the app to reveal the flag tied to that approval.

## Lab 10 (L3): SQL Injection Prevention

- Target: a hardened login/feature using parameterized queries.
- Idea: try your previous injection tricks and see they no longer work because input is not concatenated into SQL.
- Example takeaway: note how prepared statements, validation, least privilege, and logging together stop the attacks used in Labs 1–9.
