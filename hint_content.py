"""Hint content provider for SQLiLearn labs.

This module holds per-lab hint lists so app.py stays small.
"""

from typing import List, Dict


def get_hints(lab_id: int) -> List[Dict]:
    """Return progressive hints for a given lab_id.

    Hints are ordered from gentle nudges (low level) to
    more explicit guidance (higher level).
    """

    # Lab‑specific hints
    if lab_id == 1:
        return [
            {'level': 1, 'hint': 'Try entering something unexpected in the username field instead of a normal name.'},
            {'level': 2, 'hint': "Remember that SQL uses single quotes for strings. What happens if you add an extra quote?"},
            {'level': 3, 'hint': "Combine a closing quote with OR 1=1 to make the WHERE clause always true."},
            {'level': 4, 'hint': "Use '-- ' (dash dash space) to comment out the password check in the query."},
        ]

    if lab_id == 2:
        return [
            {'level': 1, 'hint': 'This lab uses the product search box, not a login form. Your input goes into a WHERE name LIKE "%<search>%" clause.'},
            {'level': 2, 'hint': 'Start by typing something simple (like test) to see normal product results and understand the query.'},
            {'level': 3, 'hint': "You can close the string and use UNION to pull data from another table. Hint: there is a table called lab_flags with a flag for this lab."},
            {'level': 4, 'hint': "Try a search payload like ' UNION SELECT 1, flag_value, 'x' FROM lab_flags WHERE lab = 2-- so the results include the flag value."},
        ]

    if lab_id == 3:
        return [
            {'level': 1, 'hint': 'Error messages can leak more than you think. Trigger one on purpose.'},
            {'level': 2, 'hint': 'Inject into the numeric ID field with extra SQL, not just numbers.'},
            {'level': 3, 'hint': 'Use functions like EXTRACTVALUE() or UPDATEXML() to force an XML error that embeds a subquery.'},
            {'level': 4, 'hint': "Have the subquery select the flag from the secret table, then read it from the database error text."},
        ]

    if lab_id == 4:
        return [
            {'level': 1, 'hint': 'Try entering test values into each form field one at a time.'},
            {'level': 2, 'hint': "Only one field is actually used in the SQL query. Which one changes behavior when you inject a quote?"},
            {'level': 3, 'hint': "The vulnerable parameter is the email field. Focus your injection there."},
            {'level': 4, 'hint': "Use an OR 1=1 or similar payload in the email field to force a match and reveal the flag."},
        ]

    if lab_id == 5:
        return [
            {'level': 1, 'hint': 'The search feature selects 3 columns from the products table.'},
            {'level': 2, 'hint': 'UNION SELECT requires the same number of columns and compatible types.'},
            {'level': 3, 'hint': "Try a UNION SELECT with three columns, pulling data from a secrets table instead of products."},
            {'level': 4, 'hint': "Filter your UNION on values that start with FLAG to extract only the flag row."},
        ]

    if lab_id == 6:
        return [
            {'level': 1, 'hint': 'Think beyond a single table. What else lives in this database?'},
            {'level': 2, 'hint': 'Use INFORMATION_SCHEMA.TABLES to list table names in the current database.'},
            {'level': 3, 'hint': 'Then use INFORMATION_SCHEMA.COLUMNS to discover which columns look like they might hold secrets.'},
            {'level': 4, 'hint': 'Once you identify the lab_flags or profile_secrets table, target it with a UNION or subquery to read the flag.'},
        ]

    if lab_id == 7:
        return [
            {'level': 1, 'hint': 'The app only tells you TRUE or FALSE for a condition, not the actual secret.'},
            {'level': 2, 'hint': 'Start with simple conditions like LENGTH(secret) > 5.'},
            {'level': 3, 'hint': 'Use SUBSTRING(secret, position, 1) combined with ASCII() to binary-search character values.'},
            {'level': 4, 'hint': 'Systematically iterate over positions until you have reconstructed FLAG{L2_BOOLEAN_BLIND}.'},
        ]

    if lab_id == 8:
        return [
            {'level': 1, 'hint': 'Pay attention to how long each request takes to respond.'},
            {'level': 2, 'hint': 'Use IF(condition, SLEEP(3), 0) so TRUE guesses cause a delay.'},
            {'level': 3, 'hint': 'Compare response times for different guesses about a single character to narrow down the correct value.'},
            {'level': 4, 'hint': 'Repeat the timing-based guessing process for each character of FLAG{L2_TIME_BLIND}.'},
        ]

    if lab_id == 9:
        return [
            {'level': 1, 'hint': 'Here the goal is to manipulate business logic (order approval), not just dump rows.'},
            {'level': 2, 'hint': 'Look at how the query chooses which orders to check: it uses user and amount together.'},
            {'level': 3, 'hint': 'Inject so that an already-approved admin order is included in the result for your request.'},
            {'level': 4, 'hint': 'When an approved order is returned for your input, the lab will expose the flag from lab_flags.'},
        ]

    if lab_id == 10:
        return [
            {'level': 1, 'hint': 'Try reusing injection payloads from earlier labs and see how the app reacts now.'},
            {'level': 2, 'hint': 'Notice that dangerous characters like quotes and comment markers are rejected or sanitized.'},
            {'level': 3, 'hint': 'Read the code or logs to spot the use of parameterized queries (placeholders instead of string concatenation).'},
            {'level': 4, 'hint': 'Think about how combining validation, least privilege, and prepared statements would have prevented each earlier lab.'},
        ]

    # Generic fallback if an unknown lab_id is requested.
    return [
        {'level': 1, 'hint': 'Review the tutorial and quiz for this lab.'},
        {'level': 2, 'hint': 'Think about where user input hits the SQL query.'},
    ]
