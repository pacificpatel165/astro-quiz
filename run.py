from app import create_app

app = create_app()

if __name__ == "__main__":
    # debug=True is fine for local WSL development only.
    # In production (Render), Gunicorn runs the app instead of this.
    app.run(debug=True, host="0.0.0.0", port=5000)
