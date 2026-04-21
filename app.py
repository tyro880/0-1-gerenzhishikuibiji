from flask import Flask, render_template
from config import Config
from models import db
from blueprints.notes import notes_bp
from blueprints.folders import folders_bp
from blueprints.search import search_bp
from blueprints.graph import graph_bp
from blueprints.trash import trash_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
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
    
    with app.app_context():
        db.create_all()
        try:
            from sqlalchemy import text
            db.session.execute(text("CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(title, content)"))
            db.session.commit()
        except Exception as e:
            print(f"FTS5 table may already exist: {e}")
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
