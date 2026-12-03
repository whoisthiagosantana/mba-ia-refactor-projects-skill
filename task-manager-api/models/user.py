import hashlib
import hmac
import re

from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from models.constants import ROLE_USER
from utils.clock import utc_now

# Formato gravado por versões anteriores; só é aceito para migrar a conta no login.
LEGACY_MD5_HASH = re.compile(r'[0-9a-f]{32}')


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        """Representação pública: o hash de senha nunca sai daqui."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def has_legacy_password(self):
        return bool(LEGACY_MD5_HASH.fullmatch(self.password))

    def check_password(self, raw_password):
        if self.has_legacy_password():
            digest = hashlib.md5(raw_password.encode()).hexdigest()
            return hmac.compare_digest(self.password, digest)
        return check_password_hash(self.password, raw_password)

    @classmethod
    def list_all(cls):
        return db.session.scalars(db.select(cls).order_by(cls.id)).all()

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalar(db.select(cls).where(cls.email == email))

    @classmethod
    def count(cls):
        return db.session.scalar(db.select(db.func.count(cls.id)))
