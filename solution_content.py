"""Per-lab solution explanations for SQLiLearn.

These give a concise description of *how* to solve
the lab (the reasoning and technique), without
returning the actual flag value.
"""

from typing import Dict, Any


def get_solution(lab_id: int) -> Dict[str, Any]:
    """Return a short solution explanation for the given lab.

    The text here mirrors the high-level guidance from howtoanswer.md
    but is served via the API so it can be shown in the UI as a
    "Show Answer Explanation" helper.
    """

    solutions = {
        1: {
            "title": "Lab 1 Solution Idea",
            "summary": (
                "Log in without knowing the real password by injecting into "
                "the username field. Close the string, add OR 1=1 to make the "
                "WHERE clause always true, and comment out the rest so the "
                "password check is skipped."
            ),
        },
        2: {
            "title": "Lab 2 Solution Idea",
            "summary": (
                "Use the product search box to inject a payload that breaks out "
                "of the LIKE pattern and uses UNION SELECT to pull data from "
                "the lab_flags table for lab 2. The idea is to make your UNION "
                "return a row where one of the columns shows the flag value."
            ),
        },
        3: {
            "title": "Lab 3 Solution Idea",
            "summary": (
                "Inject into the numeric product ID so the query calls an error-"
                "based function (like UPDATEXML/EXTRACTVALUE) with a subquery "
                "that selects the flag. The database error message then leaks "
                "the flag value back to you."
            ),
        },
        4: {
            "title": "Lab 4 Solution Idea",
            "summary": (
                "Test each input field with a simple payload (like a single quote "
                "or OR 1=1) to find which field is actually used in the SQL "
                "query. Once you identify the vulnerable field, reuse the same "
                "SQLi techniques as earlier labs to extract the flag."
            ),
        },
        5: {
            "title": "Lab 5 Solution Idea",
            "summary": (
                "Figure out how many columns the original SELECT returns, then "
                "build a UNION SELECT with the same number of columns that reads "
                "from the table/column that stores the flag. Align the flag with "
                "a visible column so it appears in the normal search results."
            ),
        },
        6: {
            "title": "Lab 6 Solution Idea",
            "summary": (
                "Abuse a stored/second-order value (like a username) that later "
                "gets used in a SQL query. First, save an injected value; then "
                "trigger a different action that uses that value in a query. Use "
                "INFORMATION_SCHEMA to discover tables/columns and then read the "
                "flag from the identified location."
            ),
        },
        7: {
            "title": "Lab 7 Solution Idea",
            "summary": (
                "Treat the application like a yes/no oracle. Inject boolean "
                "conditions that check pieces of the secret (length, character "
                "positions) and see whether the page behaves as TRUE or FALSE. "
                "By repeating this with different conditions, you can infer the "
                "flag one character at a time."
            ),
        },
        8: {
            "title": "Lab 8 Solution Idea",
            "summary": (
                "Use time-based conditions to turn the database into a timing "
                "oracle. Wrap your boolean conditions in functions like IF(..., "
                "SLEEP(n), 0) and measure whether the response is slow or fast. "
                "Those delays encode TRUE/FALSE answers that let you reconstruct "
                "the flag."
            ),
        },
        9: {
            "title": "Lab 9 Solution Idea",
            "summary": (
                "Target the business logic or stored-procedure-style query that "
                "decides whether an action is approved. Inject so the query uses "
                "an already-approved admin record or changes the logic to treat "
                "your request as approved, causing the application to reveal the "
                "flag tied to that approved action."
            ),
        },
        10: {
            "title": "Lab 10 Solution Idea",
            "summary": (
                "Confirm that your earlier SQL injection tricks no longer work "
                "because the application now uses parameterized queries, input "
                "validation, and least-privilege access. The key lesson is to "
                "compare this hardened implementation with the vulnerable ones in "
                "Labs 1	3 to see how proper defenses stop injection."
            ),
        },
    }

    # Default/fallback explanation
    default_solution = {
        "title": "Solution Idea",
        "summary": (
            "Use the hints and tutorial to identify where user input reaches "
            "the SQL query, then apply the appropriate SQL injection technique "
            "(tautology, UNION, error-based, or blind) to extract the hidden "
            "flag from the database."
        ),
    }

    return solutions.get(int(lab_id), default_solution)
