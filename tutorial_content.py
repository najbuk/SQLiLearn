"""Tutorial content provider for SQLiLearn labs.

This module contains only data/logic for tutorials so app.py
can stay focused on routing.
"""


def get_tutorial(lab_id: int) -> dict:
    """Return tutorial dict for a given lab_id.

    The structure matches what the API expects under
    /api/labs/<lab_id>/tutorial.
    """

    # Lab‑specific tutorials
    if lab_id == 1:
        return {
            'title': 'Lab 1: Basic SQL Injection Login',
            'objectives': [
                'Understand how insecure string concatenation creates SQL injection vulnerabilities',
                'Learn how attackers can bypass simple username/password checks',
                'Practice crafting basic SQL injection payloads against a login form',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Review the vulnerable query',
                    'content': (
                        "The login form sends your username and password directly into an SQL query, "
                        "for example:\n\n"
                        "SELECT * FROM users WHERE username = '"" + username + ""' AND password = '"" + password + ""';\n\n"
                        "Because user input is concatenated into the query string without proper escaping "
                        "or parameterization, an attacker can inject additional SQL logic."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Bypass authentication with OR 1=1',
                    'content': (
                        "Try entering a payload in the username field like:\n\n"
                        "    ' OR 1=1 --\n\n"
                        "and any value as the password. The resulting query becomes:\n\n"
                        "SELECT * FROM users WHERE username = '' OR 1=1 --' AND password = 'anything';\n\n"
                        "The condition OR 1=1 is always true, and the comment sequence -- ignores the rest "
                        "of the query, effectively bypassing the password check."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Locate the flag',
                    'content': (
                        "After you successfully log in using an injected payload, explore the response and UI "
                        "to find the lab flag. The flag typically follows the pattern FLAG{...}.\n\n"
                        "Once you find it, submit the exact value in the \"Submit Your Flag\" panel to complete this lab."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'login',
                'fields': ['username', 'password'],
                'endpoint_hint': 'The form simulates an insecure login backed by a users table.',
            },
        }

    if lab_id == 2:
        return {
            'title': 'Lab 2: Tautology + UNION on Product Search',
            'objectives': [
                'Understand how 1=1 tautologies affect WHERE clauses',
                'See how UNION can pull data from another table into results',
                'Use the product search box to reveal the flag from a hidden table',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Look at the product search query',
                    'content': (
                        "This lab does not use a login form. Instead, you have a product search box.\n\n"
                        "The backend builds a query like:\n\n"
                        "SELECT id, name, description FROM products WHERE name LIKE '%<search>%';\n\n"
                        "Whatever you type into the search field is placed inside the LIKE pattern."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Try a simple tautology search',
                    'content': (
                        "First, try entering something like OR 1=1-- in the search box.\n\n"
                        "Because it is still wrapped in %...%, the query becomes a literal search for that text, not a full injection yet.\n"
                        "This shows how the input is used, but does not reveal the flag."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Use UNION to read from the flag table',
                    'content': (
                        "To actually get the flag, you need to close the string and add a UNION.\n\n"
                        "For example, in the search box you can use a payload like:\n\n"
                        "    ' UNION SELECT 1, flag_value, 'x' FROM lab_flags WHERE lab = 2--\n\n"
                        "This tells the database: after the normal product results, also return rows from lab_flags. One of those rows contains the flag.\n"
                        "When you see the FLAG{...} value in the results, copy it and submit it in the flag box."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'search',
                'fields': ['search'],
                'endpoint_hint': 'The product search box is vulnerable. Use UNION to pull rows from lab_flags.',
            },
        }

    if lab_id == 3:
        return {
            'title': 'Lab 3: Error-Based SQL Injection',
            'objectives': [
                'Learn how to force SQL errors that leak data',
                'Use functions like EXTRACTVALUE/UPDATEXML to print secrets in error messages',
                'Practice extracting a flag when normal output is limited',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Cause a controlled error',
                    'content': (
                        "The app runs a query like:\n\n"
                        "SELECT * FROM products WHERE id = <Product ID>;\n\n"
                        "By injecting into the numeric ID, you can make functions like EXTRACTVALUE() or UPDATEXML() fail in a way that prints data."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Embed a subquery in the error',
                    'content': (
                        "Use a payload such as:\n\n"
                        "    1 AND EXTRACTVALUE(1, CONCAT(0x7e, (SELECT secret_value FROM error_secrets WHERE secret_key='flag'), 0x7e))\n\n"
                        "The XML function will error, but the error message contains the secret_value from the subquery."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Read the flag from the error',
                    'content': (
                        "Trigger the error, then carefully read the database error text shown by the app.\n"
                        "Locate the substring that looks like FLAG{...} and submit it to complete the lab."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'id-parameter',
                'fields': ['product_id'],
                'endpoint_hint': 'The numeric product ID is concatenated directly into the query.',
            },
        }

    if lab_id == 4:
        return {
            'title': 'Lab 4: Finding the Vulnerable Input',
            'objectives': [
                'Practice systematically testing each input field for SQL injection',
                'Learn to detect which parameter actually controls the query',
                'Understand how flags can be tied to successful exploitation of the right field',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Map the form fields',
                    'content': (
                        "The UI may expose multiple fields (email, password, username, etc.), but only some reach SQL.\n"
                        "Start with harmless input in each field and observe which ones change the behavior or results."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Inject test payloads',
                    'content': (
                        "Try simple payloads like a single quote (') or ' OR 1=1-- in each field one at a time.\n\n"
                        "The vulnerable field will cause noticeable errors or unexpected results when injected."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Use the vulnerable field to get the flag',
                    'content': (
                        "Once you know which field is injectable (email in this lab), craft a proper SQLi payload to return a real account row.\n"
                        "When the app treats that row as valid, it will return or unlock the flag for this lab."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'account-lookup',
                'fields': ['email'],
                'endpoint_hint': 'Only the email parameter is used in the WHERE clause.',
            },
        }

    if lab_id == 5:
        return {
            'title': 'Lab 5: UNION-Based SQL Injection',
            'objectives': [
                'Understand how UNION SELECT combines result sets',
                'Learn to match column count and types in UNION attacks',
                'Use UNION to pull secrets from another table into normal results',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Identify the base query',
                    'content': (
                        "The app runs something like:\n\n"
                        "SELECT id, name, price FROM products WHERE name LIKE '%<search>%';\n\n"
                        "Your injected search term is concatenated directly into the LIKE clause."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Add a UNION SELECT',
                    'content': (
                        "Because the original query selects 3 columns, your UNION must also select 3.\n"
                        "For example:\n\n"
                        "    ' UNION SELECT id, secret_data, 0 FROM secrets--\n\n"
                        "This will append rows from the secrets table into the normal product results."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Filter for the flag',
                    'content': (
                        "Refine your UNION to only return the flag row, for example by using WHERE secret_data LIKE 'FLAG%'.\n"
                        "Once the flag appears as part of the search results, submit it to finish the lab."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'search',
                'fields': ['search'],
                'endpoint_hint': 'The search term is used directly in a LIKE filter over products.',
            },
        }

    if lab_id == 6:
        return {
            'title': 'Lab 6: Database Enumeration',
            'objectives': [
                'Use SQL injection to list tables and columns',
                'Understand how INFORMATION_SCHEMA helps map the database',
                'Locate which table/column actually stores the flag',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Start with basic injection',
                    'content': (
                        "Begin with simple payloads in the username or profile-related field to confirm injection is possible.\n"
                        "Once confirmed, move on to more advanced enumeration queries."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Enumerate tables and columns',
                    'content': (
                        "Use INFORMATION_SCHEMA.TABLES and INFORMATION_SCHEMA.COLUMNS to discover what structures exist.\n\n"
                        "For example, select table_name and column_name where table_schema = DATABASE()."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Query the sensitive table',
                    'content': (
                        "After you identify tables like lab_flags or profile_secrets, target them directly with UNION or subqueries.\n"
                        "Extract the flag column and submit the value to complete the lab."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'username-lookup',
                'fields': ['injection'],
                'endpoint_hint': 'The username value is pasted into a WHERE username = ... predicate.',
            },
        }

    if lab_id == 7:
        return {
            'title': 'Lab 7: Boolean-Based Blind SQL Injection',
            'objectives': [
                'Infer secret values using TRUE/FALSE responses only',
                'Craft boolean conditions over secret columns',
                'Automate or reason through character-by-character extraction of a flag',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Understand the response pattern',
                    'content': (
                        "The app tells you whether a condition is TRUE or FALSE, but never shows the secret directly.\n"
                        "Your goal is to craft conditions that reveal information about the secret one bit at a time."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Test simple boolean conditions',
                    'content': (
                        "Use conditions like LENGTH(secret)>5 or SUBSTRING(secret,1,1)='F'.\n"
                        "If the app reports TRUE, your guess is correct; if FALSE, adjust your guess."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Reconstruct the entire flag',
                    'content': (
                        "By iterating over each character position and using conditions on ASCII codes, you can reconstruct FLAG{L2_BOOLEAN_BLIND}.\n"
                        "Keep track of the responses and gradually build the full value."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'boolean-query',
                'fields': ['username', 'condition'],
                'endpoint_hint': 'The condition is appended with AND to a WHERE clause.',
            },
        }

    if lab_id == 8:
        return {
            'title': 'Lab 8: Time-Based Blind SQL Injection',
            'objectives': [
                'Use time delays to distinguish TRUE from FALSE conditions',
                'Craft payloads that call SLEEP() or similar functions',
                'Infer the flag when no data is printed at all',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Observe baseline response time',
                    'content': (
                        "Send a normal query and note how long it takes to return.\n"
                        "You will compare this to responses that include a SLEEP()-based delay."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Inject time-based conditions',
                    'content': (
                        "Use payloads like IF(condition, SLEEP(3), 0) in the WHERE clause.\n"
                        "If your guess about the flag is correct, the response will be noticeably slower."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Extract the flag via timing side channel',
                    'content': (
                        "As with boolean-based blind SQLi, iterate over positions and ASCII ranges.\n"
                        "Use the presence or absence of delays to narrow down each character of FLAG{L2_TIME_BLIND}."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'time-query',
                'fields': ['user_id', 'condition'],
                'endpoint_hint': 'Conditions can include SLEEP() to introduce measurable delay.',
            },
        }

    if lab_id == 9:
        return {
            'title': 'Lab 9: Logic / Stored Procedure Style SQLi',
            'objectives': [
                'Understand how SQLi can target business logic, not just data',
                'Abuse approval logic for orders or actions',
                'Locate flags tied to privileged or approved operations',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Identify the approval flow',
                    'content': (
                        "The app checks orders with conditions over user and amount, then decides if they are approved.\n"
                        "Your goal is to manipulate those fields so the logic treats you like an approved admin order."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Inject into logical conditions',
                    'content': (
                        "Use UNION or OR-based conditions in user/amount fields to influence which row is matched.\n"
                        "For example, you might force the query to include an already-approved admin order."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Trigger the flag via approved state',
                    'content': (
                        "Once an order with approved=1 is returned for your input, the app exposes the flag from lab_flags.\n"
                        "Think of this as attacking business rules rather than just dumping data."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'order-logic',
                'fields': ['user', 'amount'],
                'endpoint_hint': 'The WHERE clause decides which orders are considered for approval.',
            },
        }

    if lab_id == 10:
        return {
            'title': 'Lab 10: SQL Injection Prevention',
            'objectives': [
                'See how parameterized queries block injection attempts',
                'Understand why input validation and escaping matter',
                'Compare vulnerable patterns with secure patterns from earlier labs',
            ],
            'steps': [
                {
                    'step': 1,
                    'title': 'Try your old payloads',
                    'content': (
                        "Reuse injection payloads from earlier labs (quotes, OR 1=1, UNION, etc.).\n"
                        "Notice how the app now blocks them or treats them as harmless input."
                    ),
                },
                {
                    'step': 2,
                    'title': 'Inspect the secure query pattern',
                    'content': (
                        "Instead of string concatenation, the backend uses parameterized queries like:\n\n"
                        "SELECT * FROM users WHERE username = %s AND password = %s;\n\n"
                        "User input is bound as data, so it cannot break out into SQL syntax."
                    ),
                },
                {
                    'step': 3,
                    'title': 'Connect defenses to earlier vulnerabilities',
                    'content': (
                        "Review how each earlier lab became vulnerable because of unsafe concatenation.\n"
                        "Then map those weaknesses to the defenses used here: parameterization, validation, least privilege, and logging."
                    ),
                },
            ],
            'vulnerable_app': {
                'type': 'secure-login',
                'fields': ['username', 'password'],
                'endpoint_hint': 'Inputs are validated and passed as bound parameters to the database driver.',
            },
        }

    # Default generic placeholder for any unknown lab IDs.
    return {
        'title': f'Lab {lab_id} Tutorial',
        'steps': [
            {
                'step': 1,
                'content': 'Tutorial content for this lab has not been written yet.',
            }
        ],
        'objectives': ['Work through the lab description and interface to explore this vulnerability.'],
        'vulnerable_app': {'type': 'generic', 'fields': ['payload']},
    }
