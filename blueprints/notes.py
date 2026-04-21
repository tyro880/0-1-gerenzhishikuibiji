import re
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from models import db, Note, Folder, Link

notes_bp = Blueprint('notes', __name__)

def extract_links(content):
    pattern = r'\[\[([^\]]+)\]\]'
    return re.findall(pattern, content)

def update_note_links(note_id, content):
    note = Note.query.get(note_id)
    if not note:
        return
    
    Link.query.filter_by(source_id=note_id).delete()
    db.session.commit()
    
    linked_titles = extract_links(content)
    
    for title in linked_titles:
        target = Note.query.filter_by(title=title, is_deleted=False).first()
        if target and target.id != note_id:
            existing = Link.query.filter_by(source_id=note_id, target_id=target.id).first()
            if not existing:
                link = Link(source_id=note_id, target_id=target.id)
                db.session.add(link)
    
    db.session.commit()

@notes_bp.route('/api/notes', methods=['GET'])
def get_notes():
    folder_id = request.args.get('folder_id', type=int)
    query = Note.query.filter_by(is_deleted=False)
    
    if folder_id is not None:
        query = query.filter_by(folder_id=folder_id)
    else:
        query = query.filter_by(folder_id=None)
    
    notes = query.order_by(Note.updated_at.desc()).all()
    return jsonify([note.to_dict() for note in notes])

@notes_bp.route('/api/notes/<int:note_id>', methods=['GET'])
def get_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.is_deleted:
        return jsonify({'error': 'Note not found'}), 404
    
    note_dict = note.to_dict()
    
    incoming_links = Link.query.filter_by(target_id=note_id).all()
    referencing_notes = []
    for link in incoming_links:
        ref_note = Note.query.get(link.source_id)
        if ref_note and not ref_note.is_deleted:
            referencing_notes.append({
                'id': ref_note.id,
                'title': ref_note.title,
                'preview': ref_note.get_preview()
            })
    
    note_dict['referencing_notes'] = referencing_notes
    note_dict['breadcrumb'] = [f.to_dict() for f in note.get_breadcrumb()]
    
    return jsonify(note_dict)

@notes_bp.route('/api/notes', methods=['POST'])
def create_note():
    data = request.json
    title = data.get('title', '').strip()
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    
    existing = Note.query.filter_by(title=title, is_deleted=False).first()
    if existing:
        return jsonify({'error': 'Note with this title already exists'}), 400
    
    note = Note(
        title=title,
        content=data.get('content', ''),
        folder_id=data.get('folder_id')
    )
    db.session.add(note)
    db.session.commit()
    
    update_note_links(note.id, note.content)
    
    return jsonify(note.to_dict()), 201

@notes_bp.route('/api/notes/<int:note_id>', methods=['PUT'])
def update_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.is_deleted:
        return jsonify({'error': 'Note not found'}), 404
    
    data = request.json
    
    if 'title' in data:
        title = data['title'].strip()
        if not title:
            return jsonify({'error': 'Title cannot be empty'}), 400
        
        existing = Note.query.filter(
            Note.title == title,
            Note.id != note_id,
            Note.is_deleted == False
        ).first()
        if existing:
            return jsonify({'error': 'Note with this title already exists'}), 400
        note.title = title
    
    if 'content' in data:
        note.content = data['content']
    
    if 'folder_id' in data:
        note.folder_id = data['folder_id']
    
    db.session.commit()
    update_note_links(note_id, note.content)
    
    return jsonify(note.to_dict())

@notes_bp.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.is_deleted:
        return jsonify({'error': 'Note already in trash'}), 400
    
    note.is_deleted = True
    note.deleted_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Note moved to trash'})

@notes_bp.route('/api/notes/autocomplete', methods=['GET'])
def autocomplete_notes():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])
    
    notes = Note.query.filter(
        Note.title.ilike(f'%{query}%'),
        Note.is_deleted == False
    ).limit(10).all()
    
    return jsonify([{'id': n.id, 'title': n.title} for n in notes])

@notes_bp.route('/api/notes/all-titles', methods=['GET'])
def get_all_titles():
    notes = Note.query.filter_by(is_deleted=False).all()
    return jsonify([{'id': n.id, 'title': n.title} for n in notes])
