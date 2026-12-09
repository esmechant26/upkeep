def error_response(message, status_code=400):
    return {"error": message}, status_code