from extensions import app
import app as app_routes  # Registers all routes from app/__init__.py

if __name__ == '__main__':
    app.run(debug=True)
