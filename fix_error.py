with open("auth_routes.py", "r") as f: content = f.read(); content = content.replace("Login failed", "Login failed: {e}"); exec("with open(\"auth_routes.py\", \"w\") as f: f.write(content)")
