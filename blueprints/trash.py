from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, current_app
from models import db, Note, Link

trash_bp = Blueprint('trash', __name__)

@trash_bp.route('/api/trash', methods=['GET'])
def get_trash():
    notes = Note.query.filter_by(is_deleted=True).order_by(Note.deleted_at.desc()).all()
    return jsonify([note.to_dict() for note in notes])

@trash_bp.route('/api/trash/<int:note_id>/restore', methods=['POST'])
def restore_note(note_id):
    note = Note.query.get_or_404(note_id)
    if not note.is_deleted:
        return jsonify({'error': 'Note is not in trash'}), 400
    
    note.is_deleted = False
    note.deleted_at = None
    db.session.commit()
    
    return jsonify(note.to_dict())

@trash_bp.route('/api/trash/<int:note_id>', methods=['DELETE'])
def permanent_delete(note_id):
    note = Note.query.get_or_404(note_id)
    if not note.is_deleted:
        return jsonify({'error': 'Note is not in trash'}), 400
    
    db.session.delete(note)
    db.session.commit()
    
    return jsonify({'message': 'Note permanently deleted'})

@trash_bp.route('/api/trash/empty', methods=['DELETE'])
def empty_trash():
    notes = Note.query.filter_by(is_deleted=True).all()
    for note in notes:
        db.session.delete(note)
    db.session.commit()
    
    return jsonify({'message': 'Trash emptied'})

@trash_bp.route('/api/trash/cleanup', methods=['POST'])
def cleanup_old():
    cutoff_date = datetime.utcnow() - timedelta(days=current_app.config['TRASH_DAYS'])
    old_notes = Note.query.filter(
        Note.is_deleted == True,
        Note.deleted_at < cutoff_date
    ).all()
    
    count = len(old_notes)
    for note in old_notes:
        db.session.delete(note)
    db.session.commit()
    
    return jsonify({
        'message': f'Cleaned up {count} old notes',
        'count': count
    })
