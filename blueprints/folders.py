from flask import Blueprint, request, jsonify
from models import db, Folder, Note

folders_bp = Blueprint('folders', __name__)

def build_folder_tree(folders, parent_id=None):
    tree = []
    for folder in folders:
        if folder.parent_id == parent_id:
            folder_dict = folder.to_dict()
            folder_dict['children'] = build_folder_tree(folders, folder.id)
            folder_dict['notes_count'] = Note.query.filter_by(
                folder_id=folder.id, 
                is_deleted=False
            ).count()
            tree.append(folder_dict)
    return tree

@folders_bp.route('/api/folders', methods=['GET'])
def get_folders():
    folders = Folder.query.order_by(Folder.name).all()
    tree = build_folder_tree(folders)
    return jsonify(tree)

@folders_bp.route('/api/folders/<int:folder_id>', methods=['GET'])
def get_folder(folder_id):
    folder = Folder.query.get_or_404(folder_id)
    return jsonify(folder.to_dict())

@folders_bp.route('/api/folders', methods=['POST'])
def create_folder():
    data = request.json
    name = data.get('name', '').strip()
    
    if not name:
        return jsonify({'error': 'Name is required'}), 400
    
    parent_id = data.get('parent_id')
    if parent_id is not None:
        parent = Folder.query.get(parent_id)
        if not parent:
            return jsonify({'error': 'Parent folder not found'}), 404
    
    folder = Folder(name=name, parent_id=parent_id)
    db.session.add(folder)
    db.session.commit()
    
    return jsonify(folder.to_dict()), 201

@folders_bp.route('/api/folders/<int:folder_id>', methods=['PUT'])
def update_folder(folder_id):
    folder = Folder.query.get_or_404(folder_id)
    data = request.json
    
    if 'name' in data:
        name = data['name'].strip()
        if not name:
            return jsonify({'error': 'Name cannot be empty'}), 400
        folder.name = name
    
    if 'parent_id' in data:
        parent_id = data['parent_id']
        if parent_id is not None:
            if parent_id == folder_id:
                return jsonify({'error': 'Cannot move folder into itself'}), 400
            parent = Folder.query.get(parent_id)
            if not parent:
                return jsonify({'error': 'Parent folder not found'}), 404
        folder.parent_id = parent_id
    
    db.session.commit()
    return jsonify(folder.to_dict())

@folders_bp.route('/api/folders/<int:folder_id>', methods=['DELETE'])
def delete_folder(folder_id):
    folder = Folder.query.get_or_404(folder_id)
    
    notes_count = Note.query.filter_by(folder_id=folder_id, is_deleted=False).count()
    if notes_count > 0:
        return jsonify({'error': 'Folder is not empty'}), 400
    
    if folder.children:
        return jsonify({'error': 'Folder has subfolders'}), 400
    
    db.session.delete(folder)
    db.session.commit()
    return jsonify({'message': 'Folder deleted'})
