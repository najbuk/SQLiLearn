"""Vulnerable app simulation handlers for educational labs.

This module contains the core logic for the `/api/labs/<lab_id>/vulnerable-app`
endpoint so that `app.py` can stay small and focused on routing.
"""

from flask import jsonify, session


def handle_vulnerable_app(lab_id, data):
    """Handle vulnerable app simulations for the given lab_id.

    Returns a Flask (response, status_code) tuple, mirroring the original
    api_vulnerable_app behaviour.
    """
    # Lab 6: Second-Order SQLi (uses vulnerable-app for session storage)
    if lab_id == 6:
        action = data.get("action", "view")

        if action == "register":
            username = data.get("username", "")
            # Store potentially malicious username
            session["lab6_stored_username"] = username

            return jsonify({
                "success": True,
                "message": "Registration successful. Now try viewing your profile.",
                "hint": "The payload is stored. It will be executed when retrieved later.",
            }), 200

        elif action == "view_profile":
            stored_username = session.get("lab6_stored_username", "user")
            query = f"SELECT * FROM user_profiles WHERE username = '{stored_username}'"

            # Check if stored username contains SQLi
            if "'" in stored_username and (
                "UNION" in stored_username.upper() or "OR" in stored_username.upper()
            ):
                return jsonify({
                    "success": True,
                    "vulnerable": True,
                    "message": "🎉 Second-order injection successful!",
                    "query": query,
                    "flag": "FLAG{L2_ENUM_DB}",
                    "explanation": "Your malicious payload was stored safely, then executed when retrieved in a different context.",
                }), 200

            return jsonify({
                "success": False,
                "message": "Profile loaded",
                "query": query,
                "hint": "Register with a malicious username, then view the profile.",
            }), 200

    # Other labs should use Docker endpoints instead
    elif 1 <= lab_id <= 10:
        return jsonify({
            "success": False,
            "vulnerable": False,
            "message": "This lab uses Docker mode",
            "hint": "This lab runs on real MySQL. Use the lab interface to execute queries.",
            "docker_required": True,
        }), 400

    # Lab 7: Advanced UNION Attacks (unreachable with current ordering, kept as-is)
    elif lab_id == 7:
        payload = data.get("payload", "")
        query = f"SELECT product_name, price FROM products WHERE category = '{payload}'"

        # Check for information_schema usage
        if (
            "INFORMATION_SCHEMA" in payload.upper()
            or "TABLE_NAME" in payload.upper()
            or "COLUMN_NAME" in payload.upper()
        ):
            return jsonify({
                "success": True,
                "vulnerable": True,
                "message": "🎉 Advanced UNION attack successful!",
                "query": query,
                "result": {
                    "products": [
                        {"product_name": "Laptop", "price": "999"},
                    ],
                    "extracted_tables": [
                        "users",
                        "admin_keys",
                        "sensitive_data",
                        "passwords",
                    ],
                    "extracted_columns": [
                        "username",
                        "password",
                        "email",
                        "secret_key",
                        "api_token",
                    ],
                },
                "flag": "FLAG{ADV4NC3D_UN10N_PWND}",
                "explanation": "You successfully used information_schema to map the entire database structure and extract sensitive metadata.",
            }), 200
        elif "UNION" in payload.upper() and "SELECT" in payload.upper():
            return jsonify({
                "success": True,
                "vulnerable": True,
                "message": "Good! But try using information_schema for deeper enumeration.",
                "query": query,
                "hint": "Use information_schema.tables and information_schema.columns to map the database.",
            }), 200
        else:
            return jsonify({
                "success": False,
                "vulnerable": False,
                "message": "Product search results",
                "query": query,
                "result": [{"product_name": "Laptop", "price": "999"}],
                "hint": "Try UNION with information_schema to enumerate database structure.",
            }), 200

    # Lab 8: Out-of-Band SQLi
    elif lab_id == 8:
        payload = data.get("payload", "")
        query = f"SELECT * FROM logs WHERE log_id = '{payload}'"

        # Check for OOB techniques
        if any(
            keyword in payload.upper()
            for keyword in ["LOAD_FILE", "XP_DIRTREE", "UTL_HTTP", "UTL_INADDR"]
        ):
            return jsonify({
                "success": True,
                "vulnerable": True,
                "message": "🎉 Out-of-band exfiltration successful!",
                "query": query,
                "dns_request": "Detected DNS query to: admin-password-hash123.attacker.com",
                "http_request": "HTTP GET to attacker.com/?data=sensitive_information",
                "flag": "FLAG{0UT_0F_B4ND_D4T4}",
                "explanation": "You successfully used out-of-band techniques to exfiltrate data through DNS/HTTP channels.",
            }), 200
        elif "UNION" in payload.upper() or "SELECT" in payload.upper():
            return jsonify({
                "success": False,
                "vulnerable": True,
                "message": "Normal SQLi detected, but no output available. Try out-of-band methods.",
                "query": query,
                "hint": "Use LOAD_FILE or DNS exfiltration functions to send data externally.",
            }), 200
        else:
            return jsonify({
                "success": False,
                "vulnerable": False,
                "message": "No output displayed",
                "query": query,
                "hint": "This application shows no output. Try out-of-band data exfiltration techniques.",
            }), 200

    # Lab 9: WAF Bypass Techniques
    elif lab_id == 9:
        payload = data.get("payload", "")

        # Simulate WAF detection
        blocked_keywords = ["UNION", "SELECT", "OR", "AND", "--", "#", "/*"]
        is_blocked = any(keyword in payload.upper() for keyword in blocked_keywords)

        # Check for bypass techniques
        has_case_variation = any(
            c.isupper() and c.islower() for word in payload.split() for c in word
        )
        has_comments = "/**/" in payload
        has_encoding = "%" in payload

        if (has_case_variation or has_comments or has_encoding) and "UNION" in payload.upper():
            return jsonify({
                "success": True,
                "vulnerable": True,
                "message": "🎉 WAF bypassed successfully!",
                "waf_status": "BYPASSED",
                "bypass_technique": "Case variation/Comment injection/Encoding detected",
                "query": f"SELECT * FROM products WHERE name = '{payload}'",
                "result": {"admin": "secretpass", "flag_location": "hidden_table"},
                "flag": "FLAG{W4F_BYP4SS_M4ST3R}",
                "explanation": "You successfully evaded WAF detection using obfuscation techniques.",
            }), 200
        elif is_blocked:
            return jsonify({
                "success": False,
                "vulnerable": False,
                "message": "🛡️ WAF BLOCKED: Malicious pattern detected",
                "waf_status": "BLOCKED",
                "detected_pattern": "SQL Injection keywords detected",
                "hint": "Try case variation (UnIoN), comments (UN/**/ION), or encoding (%55NION).",
            }), 200
        else:
            return jsonify({
                "success": False,
                "vulnerable": False,
                "message": "Search results",
                "query": f"SELECT * FROM products WHERE name = '{payload}'",
                "hint": "Try SQL injection, but note that a WAF is protecting this application.",
            }), 200

    # Lab 10: Final Challenge
    elif lab_id == 10:
        payload = data.get("payload", "")
        challenge_step = data.get("step", 1)

        # Multi-stage challenge
        if challenge_step == 1:
            # Step 1: Authentication bypass
            if "'" in payload and ("OR" in payload.upper() or "1=1" in payload):
                return jsonify({
                    "success": True,
                    "vulnerable": True,
                    "message": "✅ Step 1/3 Complete: Authentication bypassed",
                    "next_step": 2,
                    "hint": "Now enumerate the database structure using UNION and information_schema.",
                }), 200

        elif challenge_step == 2:
            # Step 2: Database enumeration
            if "INFORMATION_SCHEMA" in payload.upper() or "TABLE_NAME" in payload.upper():
                return jsonify({
                    "success": True,
                    "vulnerable": True,
                    "message": "✅ Step 2/3 Complete: Database structure mapped",
                    "tables_found": ["users", "secret_flags", "admin_panel"],
                    "next_step": 3,
                    "hint": "Extract the flag from the secret_flags table, but watch out for WAF protection.",
                }), 200

        elif challenge_step == 3:
            # Step 3: Final extraction with WAF bypass
            has_bypass = "/**/" in payload or any(
                c.isupper() for c in payload if c.isalpha()
            )
            has_extraction = "UNION" in payload.upper() and "SECRET" in payload.upper()

            if has_bypass and has_extraction:
                return jsonify({
                    "success": True,
                    "vulnerable": True,
                    "message": "🎉🎉🎉 FINAL CHALLENGE COMPLETE! Congratulations!",
                    "flag": "FLAG{F1N4L_CH4LL3NG3_C0MPL3T3}",
                    "completion_message": "You have mastered SQL Injection! You successfully:\n- Bypassed authentication\n- Enumerated database structure\n- Evaded WAF protection\n- Extracted sensitive data",
                    "explanation": "You demonstrated comprehensive SQL injection skills by combining multiple advanced techniques.",
                }), 200
            else:
                return jsonify({
                    "success": False,
                    "message": "WAF blocked your attempt. Try combining bypass techniques with data extraction.",
                    "hint": "Use comment injection or case variation to bypass WAF while extracting from secret_flags table.",
                }), 200

        return jsonify({
            "success": False,
            "message": "Final Challenge - Multi-stage attack required",
            "current_step": challenge_step,
            "hint": "Start with authentication bypass (step 1).",
        }), 200

    return jsonify({"error": "Lab not found"}), 404
