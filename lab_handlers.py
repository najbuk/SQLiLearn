from flask import jsonify
import time


def handle_execute_sql(lab_id, data, execute_sql_on_docker, is_docker_available):
    """Shared handler for /api/labs/<lab_id>/execute-sql.

    Contains the per-lab branching logic and returns
    (jsonify(...), status_code).
    """

    # Docker availability check
    if not is_docker_available(lab_id):
        return jsonify({
            'success': False,
            'docker_available': False,
            'message': 'Docker database not available. This lab requires Docker.',
            'hint': 'Start Docker containers with: .\\start-docker.bat and refresh this page.'
        }), 200

    # Lab-specific logic (extracted from app.api_execute_sql)

    # Lab 1: Login form (intentionally vulnerable)
    if lab_id == 1:
        username = data.get('username', '')
        password = data.get('password', '')

        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])
            if len(rows) > 0:
                flag_found = None
                for row in rows:
                    if 'secret' in str(row).lower() or 'flag' in str(row).lower():
                        for _, value in row.items():
                            if isinstance(value, str) and value.startswith('FLAG{'):
                                flag_found = value
                                break

                if not flag_found:
                    flag_query = "SELECT secret_value FROM secrets WHERE secret_type = 'flag'"
                    flag_result = execute_sql_on_docker(lab_id, flag_query)
                    if flag_result.get('success') and flag_result.get('results'):
                        flag_found = flag_result['results'][0].get('secret_value')

                return jsonify({
                    'success': True,
                    'vulnerable': True,
                    'docker_mode': True,
                    'message': '\ud83c\udf89 SQL Injection successful! Authentication bypassed.',
                    'query': query,
                    'results': rows,
                    'row_count': len(rows),
                    'flag': flag_found if flag_found else 'FLAG{SQL_1NJ3CT10N_B4S1CS}',
                    'execution_time': result.get('execution_time'),
                    'explanation': 'Your SQL injection manipulated the query to bypass authentication!'
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'docker_mode': True,
                    'message': 'Login failed. No matching credentials.',
                    'query': query,
                    'hint': 'Try using OR logic to make the WHERE clause always true.'
                }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': '\u274c SQL Error',
                'query': query,
                'error': result.get('error'),
                'error_code': result.get('error_code'),
                'hint': 'SQL syntax error. Check your injection payload.'
            }), 200

    # Lab 2: Search/UNION attack
    elif lab_id == 2:
        search = data.get('search', '')

        query = f"SELECT id, name, description FROM products WHERE name LIKE '%{search}%'"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])

            flag_found = None
            for row in rows:
                for _, value in row.items():
                    if isinstance(value, str) and value.startswith('FLAG{'):
                        flag_found = value
                        break

            if 'UNION' in search.upper() and len(rows) > 0:
                return jsonify({
                    'success': True,
                    'vulnerable': True,
                    'docker_mode': True,
                    'message': '\ud83c\udf89 UNION-based injection successful!',
                    'query': query,
                    'results': rows,
                    'row_count': len(rows),
                    'flag': flag_found if flag_found else 'FLAG{UN10N_S3L3CT_M4ST3R}',
                    'execution_time': result.get('execution_time'),
                    'explanation': 'You used UNION to combine results and extract data from other tables!'
                }), 200
            else:
                return jsonify({
                    'success': True,
                    'docker_mode': True,
                    'message': 'Search results displayed',
                    'query': query,
                    'results': rows,
                    'row_count': len(rows),
                    'hint': 'Try using UNION SELECT to extract data from other tables like users or hidden_data.'
                }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': '\u274c SQL Error',
                'query': query,
                'error': result.get('error'),
                'hint': 'SQL error - this can be useful! Error-based SQLi uses these messages to extract data.'
            }), 200

    # Lab 3: Error-based
    elif lab_id == 3:
        import re

        product_id = data.get('product_id', '')

        # Use the products table defined in docker/lab3-init.sql
        query = f"SELECT * FROM products WHERE id = {product_id}"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])
            flag_found = None
            for row in rows:
                for _, value in row.items():
                    if isinstance(value, str) and value.startswith('FLAG{'):
                        flag_found = value

            return jsonify({
                'success': True,
                'docker_mode': True,
                'message': 'Query executed',
                'query': query,
                'results': rows,
                'row_count': len(rows),
                'flag': flag_found,
                'execution_time': result.get('execution_time')
            }), 200
        else:
            error_msg = result.get('error', '')
            flag_found = None

            if 'FLAG{' in error_msg:
                match = re.search(r'FLAG\{[^}]+\}', error_msg)
                if match:
                    flag_found = match.group(0)

            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': '\u274c Database Error',
                'query': query,
                'error': error_msg,
                'error_code': result.get('error_code'),
                'flag': flag_found if flag_found else None,
                'hint': 'Error messages can leak information! Try EXTRACTVALUE() or UPDATEXML() with a subquery that selects secret_value from error_secrets.'
            }), 200

    # Lab 4: Find vulnerable input on accounts table
    elif lab_id == 4:
        email = data.get('email', '')

        query = f"SELECT * FROM accounts WHERE email = '{email}'"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])
            has_results = len(rows) > 0

            flag_query = "SELECT flag_value FROM lab_flags WHERE lab = 4 LIMIT 1"
            flag_result = execute_sql_on_docker(lab_id, flag_query)
            flag_value = None
            if flag_result.get('success') and flag_result.get('results'):
                flag_value = flag_result['results'][0].get('flag_value')

            # Mark the request as having exploited the vulnerability when a
            # matching account is returned. This lets the frontend show the
            # green success state and reveal the flag when using the
            # injection payload from the hint.
            return jsonify({
                'success': has_results,
                'vulnerable': has_results,
                'docker_mode': True,
                'message': 'Account found' if has_results else 'Account not found',
                'query': query,
                'exists': has_results,
                'flag': flag_value if has_results else None,
                'execution_time': result.get('execution_time'),
                'hint': 'Try injecting into each field (email vs others) and see which one actually changes the query behavior.'
            }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': 'Query failed',
                'query': query,
                'error': result.get('error'),
                'hint': 'Boolean-style hints still apply: you can use AND/OR to test conditions in the email field.'
            }), 200

    # Lab 5: UNION-based SQLi against products/secrets
    elif lab_id == 5:
        search = data.get('search', '')

        query = f"SELECT id, name, price FROM products WHERE name LIKE '%{search}%'"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])

            flag_found = None
            for row in rows:
                for value in row.values():
                    if isinstance(value, str) and value.startswith('FLAG{'):
                        flag_found = value
                        break
                if flag_found:
                    break

            return jsonify({
                'success': True,
                'docker_mode': True,
                'message': '\ud83c\udf89 UNION-based injection successful!' if flag_found else 'Search executed',
                'query': query,
                'results': rows,
                'row_count': len(rows),
                'flag': flag_found,
                'execution_time': result.get('execution_time'),
                'hint': 'Use UNION SELECT to align column count and pull data from secrets.secret_data (e.g., FLAG{L2_UNION_SQLI}).'
            }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': '\u274c SQL Error',
                'query': query,
                'error': result.get('error'),
                'hint': 'If you get column count errors, adjust your UNION SELECT to match 3 columns.'
            }), 200

    # Lab 6: Database enumeration on classic users table
    elif lab_id == 6:
        injection = data.get('injection', '')

        query = f"SELECT * FROM users WHERE username = '{injection}'"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])
            flag_query = "SELECT flag_value FROM lab_flags WHERE lab = 6 LIMIT 1"
            flag_result = execute_sql_on_docker(lab_id, flag_query)
            flag_value = None
            if flag_result.get('success') and flag_result.get('results'):
                flag_value = flag_result['results'][0].get('flag_value')

            return jsonify({
                'success': True,
                'docker_mode': True,
                'message': 'Query executed',
                'query': query,
                'results': rows,
                'row_count': len(rows),
                'flag': flag_value,
                'hint': 'Use UNION/INFORMATION_SCHEMA tricks to list tables/columns in profiles_db and discover where sensitive data lives.'
            }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': 'Query failed',
                'query': query,
                'error': result.get('error'),
                'hint': 'Start simple: test with normal usernames, then add UNION or INFORMATION_SCHEMA payloads.'
            }), 200

    # Lab 7: Boolean-based blind SQLi on credentials.secret
    elif lab_id == 7:
        username = data.get('username', 'admin')
        condition = data.get('condition', '')

        base = f"username = '{username}'"
        if condition:
            where_clause = f"{base} AND {condition}"
        else:
            where_clause = base

        query = f"SELECT id FROM credentials WHERE {where_clause}"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])
            exists = len(rows) > 0

            return jsonify({
                'success': True,
                'docker_mode': True,
                'message': 'Condition is TRUE' if exists else 'Condition is FALSE',
                'query': query,
                'exists': exists,
                'hint': 'Craft conditions like LENGTH(secret)>5 or ASCII(SUBSTRING(secret,1,1))>70 to infer each character of FLAG{L2_BOOLEAN_BLIND}.'
            }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': 'Query failed',
                'query': query,
                'error': result.get('error')
            }), 200

    # Lab 8: Time-based blind SQLi using SLEEP on users table
    elif lab_id == 8:
        user_id = data.get('user_id', '1')
        condition = data.get('condition', '')

        base = f"id = {user_id}"
        if condition:
            where_clause = f"{base} AND {condition}"
        else:
            where_clause = base

        query = f"SELECT * FROM users WHERE {where_clause}"

        start_time = time.time()
        result = execute_sql_on_docker(lab_id, query)
        total_time = time.time() - start_time

        if result.get('success'):
            delay_detected = total_time > 2.0
            return jsonify({
                'success': True,
                'docker_mode': True,
                'message': 'Query executed',
                'query': query,
                'execution_time': round(total_time, 2),
                'delay_detected': delay_detected,
                'hint': 'Use IF(condition, SLEEP(3), 0) in the condition to test guesses about the FLAG{L2_TIME_BLIND} value based on response time.'
            }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': 'Query failed',
                'query': query,
                'error': result.get('error'),
                'execution_time': round(total_time, 2)
            }), 200

    # Lab 9: Logic / stored procedure style SQLi on orders.approved
    elif lab_id == 9:
        user = data.get('user', 'user')
        amount = data.get('amount', 0)

        query = f"SELECT * FROM orders WHERE user = '{user}' AND amount = {amount}"

        result = execute_sql_on_docker(lab_id, query)

        if result.get('success'):
            rows = result.get('results', [])
            approved_any = any(row.get('approved') for row in rows)

            flag_query = "SELECT flag_value FROM lab_flags WHERE lab = 9 LIMIT 1"
            flag_result = execute_sql_on_docker(lab_id, flag_query)
            flag_value = None
            if flag_result.get('success') and flag_result.get('results'):
                flag_value = flag_result['results'][0].get('flag_value')

            # Treat matching the approved admin order as a successful
            # exploitation of the business-logic flaw so the frontend
            # shows the green success state and reveals the flag.
            return jsonify({
                'success': approved_any,
                'vulnerable': approved_any,
                'docker_mode': True,
                'message': 'Order approved!' if approved_any else 'Order not approved',
                'query': query,
                'results': rows,
                'approved': approved_any,
                'flag': flag_value if approved_any else None,
                'hint': "Manipulate the user or amount field so that you read or trigger the admin's approved order logic."
            }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': 'Query failed',
                'query': query,
                'error': result.get('error')
            }), 200

    # Lab 10: SQL injection prevention (secure queries)
    elif lab_id == 10:
        username = data.get('username', '')
        password = data.get('password', '')

        if any(c in username for c in ["'", '"', ';', '-', '#']) or any(c in password for c in ["'", '"', ';', '-', '#']):
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': 'Potential SQL injection detected and blocked.',
                'query': None,
                'hint': 'This lab shows how input validation + parameterized queries stop SQLi. No flag is leaked via injection here.',
                'flag': 'FLAG{L3_PREVENTION}'
            }), 200

        query = f"SELECT * FROM users WHERE username = %s AND password = %s"

        result = execute_sql_on_docker(lab_id, query, params=(username, password))

        if result.get('success'):
            rows = result.get('results', [])
            is_admin = any(row.get('username') == 'admin' for row in rows)

            return jsonify({
                'success': True,
                'docker_mode': True,
                'message': 'Secure login example (no injection).',
                'query': query,
                'results': rows,
                'row_count': len(rows),
                'is_admin': is_admin,
                'flag': 'FLAG{L3_PREVENTION}',
                'hint': 'Even with tricky input, parameterized queries keep the SQL structure fixed so injection fails.'
            }), 200
        else:
            return jsonify({
                'success': False,
                'docker_mode': True,
                'message': 'Login failed (secure query).',
                'query': query,
                'error': result.get('error')
            }), 200

    # Unknown lab
    return jsonify({
        'success': False,
        'message': f'Lab {lab_id} not found or not configured.'
    }), 404
