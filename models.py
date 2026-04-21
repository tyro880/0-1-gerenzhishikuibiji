from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event, text

db = SQLAlchemy()

class Folder(db.Model):
    __tablename__ = 'folders'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('folders.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    parent = db.relationship('Folder', remote_side=[id], backref='children')
    notes = db.relationship('Note', backref='folder', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_path(self):
        path = []
        current = self
        while current:
            path.insert(0, current)
            current = current.parent
        return path

class Note(db.Model):
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False, default='')
    folder_id = db.Column(db.Integer, db.ForeignKey('folders.id'), nullable=True)
    is_deleted = db.Column(db.Boolean, default=False)
    deleted_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    outbound_links = db.relationship(
        'Link',
        foreign_keys='Link.source_id',
        backref='source_note',
        cascade='all, delete-orphan'
    )
    inbound_links = db.relationship(
        'Link',
        foreign_keys='Link.target_id',
        backref='target_note',
        cascade='all, delete-orphan'
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'folder_id': self.folder_id,
            'is_deleted': self.is_deleted,
            'deleted_at': self.deleted_at.isoformat() if self.deleted_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_breadcrumb(self):
        if not self.folder:
            return []
        return self.folder.get_path()
    
    def get_preview(self, length=100):
        text = self.content
        text = text.replace('#', '').replace('*', '').replace('`', '')
        text = text.replace('\n', ' ').strip()
        if len(text) > length:
            return text[:length] + '...'
        return text

note_tags = db.Table('note_tags',
    db.Column('note_id', db.Integer, db.ForeignKey('notes.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tags.id'), primary_key=True)
)

class Tag(db.Model):
    __tablename__ = 'tags'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    color = db.Column(db.String(20), default='#007bff')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    notes = db.relationship('Note', secondary=note_tags, backref=db.backref('tags', lazy='dynamic'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'color': self.color,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Link(db.Model):
    __tablename__ = 'links'
    
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.Integer, db.ForeignKey('notes.id'), nullable=False)
    target_id = db.Column(db.Integer, db.ForeignKey('notes.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('source_id', 'target_id'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'source_id': self.source_id,
            'target_id': self.target_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }



@event.listens_for(Note, 'after_insert')
def note_after_insert(mapper, connection, target):
    try:
        connection.execute(
            text("INSERT INTO notes_fts(rowid, title, content) VALUES(:id, :title, :content)"),
            {'id': target.id, 'title': target.title, 'content': target.content}
        )
    except Exception:
        pass

@event.listens_for(Note, 'after_update')
def note_after_update(mapper, connection, target):
    try:
        connection.execute(
            text("UPDATE notes_fts SET title = :title, content = :content WHERE rowid = :id"),
            {'id': target.id, 'title': target.title, 'content': target.content}
        )
    except Exception:
        pass

@event.listens_for(Note, 'after_delete')
def note_after_delete(mapper, connection, target):
    try:
        connection.execute(
            text("DELETE FROM notes_fts WHERE rowid = :id"),
            {'id': target.id}
        )
    except Exception:
        pass
