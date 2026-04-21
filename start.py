from flask import Flask, render_template
from config import Config
from models import db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    from blueprints.notes import notes_bp
    from blueprints.folders import folders_bp
    from blueprints.search import search_bp
    from blueprints.graph import graph_bp
    from blueprints.trash import trash_bp
    
    app.register_blueprint(notes_bp)
    app.register_blueprint(folders_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(graph_bp)
    app.register_blueprint(trash_bp)
    
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/graph')
    def graph():
        return render_template('graph.html')
    
    @app.route('/trash')
    def trash_page():
        return render_template('trash.html')
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("=" * 50)
    print("Starting Knowledge Base System")
    print("=" * 50)
    print(f"Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"Running on: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=False, host='127.0.0.1', port=5000)
