from flask import Blueprint, request, jsonify
from sqlalchemy import text
from models import db, Note

search_bp = Blueprint('search', __name__)

@search_bp.route('/api/search', methods=['GET'])
def search_notes():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])
    
    sql = text("""
        SELECT 
            n.rowid as id,
            n.title,
            n.content,
            snippet(notes_fts, 1, '<mark>', '</mark>', '...', 20) as title_snippet,
            snippet(notes_fts, 2, '<mark>', '</mark>', '...', 50) as content_snippet,
            rank
        FROM notes_fts n
        JOIN notes ON notes.id = n.rowid
        WHERE notes_fts MATCH :query
        AND notes.is_deleted = 0
        ORDER BY rank
        LIMIT 20
    """)
    
    results = db.session.execute(sql, {'query': query})
    
    search_results = []
    for row in results:
        search_results.append({
            'id': row.id,
            'title': row.title,
            'title_snippet': row.title_snippet,
            'content_snippet': row.content_snippet
        })
    
    return jsonify(search_results)

@search_bp.route('/api/search/simple', methods=['GET'])
def simple_search():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])
    
    notes = Note.query.filter(
        Note.is_deleted == False,
        (Note.title.ilike(f'%{query}%')) | (Note.content.ilike(f'%{query}%'))
    ).order_by(Note.updated_at.desc()).limit(20).all()
    
    results = []
    for note in notes:
        results.append({
            'id': note.id,
            'title': note.title,
            'preview': note.get_preview(150)
        })
    
    return jsonify(results)
