from sqlalchemy.orm import joinedload

from database import db
from models.constants import (CLOSED_STATUSES, DEFAULT_PRIORITY, MAX_TITLE_LENGTH,
                              STATUS_DONE, STATUS_PENDING)
from utils.clock import utc_now


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(MAX_TITLE_LENGTH), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    def is_overdue(self, now):
        return bool(self.due_date and self.due_date < now and self.status not in CLOSED_STATUSES)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else [],
        }

    def to_detail_dict(self, now):
        return {**self.to_dict(), 'overdue': self.is_overdue(now)}

    def to_list_dict(self, now):
        return {
            **self.to_detail_dict(now),
            'user_name': self.user.name if self.user else None,
            'category_name': self.category.name if self.category else None,
        }

    def to_user_task_dict(self, now):
        data = self.to_detail_dict(now)
        fields = ('id', 'title', 'description', 'status', 'priority', 'created_at', 'due_date', 'overdue')
        return {field: data[field] for field in fields}

    @classmethod
    def list_with_relations(cls):
        query = db.select(cls).options(joinedload(cls.user), joinedload(cls.category)).order_by(cls.id)
        return db.session.scalars(query).all()

    @classmethod
    def list_by_user(cls, user_id):
        query = db.select(cls).where(cls.user_id == user_id).order_by(cls.id)
        return db.session.scalars(query).all()

    @classmethod
    def search(cls, text=None, status=None, priority=None, user_id=None):
        query = db.select(cls).order_by(cls.id)
        if text:
            pattern = f'%{text}%'
            query = query.where(db.or_(cls.title.like(pattern), cls.description.like(pattern)))
        if status:
            query = query.where(cls.status == status)
        if priority is not None:
            query = query.where(cls.priority == priority)
        if user_id is not None:
            query = query.where(cls.user_id == user_id)
        return db.session.scalars(query).all()

    @classmethod
    def _overdue_conditions(cls, now):
        return (cls.due_date < now, cls.status.not_in(CLOSED_STATUSES))

    @classmethod
    def list_overdue(cls, now):
        query = db.select(cls).where(*cls._overdue_conditions(now)).order_by(cls.id)
        return db.session.scalars(query).all()

    @classmethod
    def count(cls, *conditions):
        return db.session.scalar(db.select(db.func.count(cls.id)).where(*conditions))

    @classmethod
    def count_overdue(cls, now):
        return cls.count(*cls._overdue_conditions(now))

    @classmethod
    def count_by(cls, column):
        query = db.select(column, db.func.count(cls.id)).group_by(column)
        return dict(db.session.execute(query).all())

    @classmethod
    def totals_by_user(cls):
        """Mapa user_id -> (total de tasks, tasks concluídas)."""
        done = db.func.sum(db.case((cls.status == STATUS_DONE, 1), else_=0))
        query = db.select(cls.user_id, db.func.count(cls.id), done).group_by(cls.user_id)
        return {user_id: (total, completed) for user_id, total, completed in db.session.execute(query)}

    @classmethod
    def delete_by_user(cls, user_id):
        db.session.execute(db.delete(cls).where(cls.user_id == user_id))
