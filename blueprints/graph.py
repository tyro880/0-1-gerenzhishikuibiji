from flask import Blueprint, jsonify
from models import db, Note, Link

graph_bp = Blueprint('graph', __name__)

@graph_bp.route('/api/graph', methods=['GET'])
def get_graph_data():
    notes = Note.query.filter_by(is_deleted=False).all()
    links = Link.query.all()
    
    nodes = []
    for note in notes:
        nodes.append({
            'id': note.id,
            'title': note.title,
            'group': note.folder_id or 0
        })
    
    edges = []
    for link in links:
        source = Note.query.get(link.source_id)
        target = Note.query.get(link.target_id)
        if source and target and not source.is_deleted and not target.is_deleted:
            edges.append({
                'source': link.source_id,
                'target': link.target_id
            })
    
    return jsonify({
        'nodes': nodes,
        'links': edges
    })
