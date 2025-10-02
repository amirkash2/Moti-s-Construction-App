from datetime import datetime
from .. import db

class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    project_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    address = db.Column(db.String(500))
    city = db.Column(db.String(100))
    county = db.Column(db.String(100))
    zip_code = db.Column(db.String(10))
    project_type = db.Column(db.Enum(
        'residential', 'commercial', 'industrial', 'institutional',
        'infrastructure', 'renovation', 'seismic_retrofit', name='project_types'
    ))

    # Project status
    status = db.Column(db.Enum(
        'planning', 'in_review', 'approved', 'on_hold', 'rejected', 'completed', name='project_status'
    ), default='planning')

    # Relationships
    submitter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Special requirements
    requires_seismic_review = db.Column(db.Boolean, default=True)  # California default
    requires_accessibility_review = db.Column(db.Boolean, default=True)
    requires_title24_compliance = db.Column(db.Boolean, default=True)
    jurisdiction = db.Column(db.String(100))  # Local building department

    # Dates
    submission_date = db.Column(db.DateTime, default=datetime.utcnow)
    review_due_date = db.Column(db.DateTime)
    completion_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    drawings = db.relationship('Drawing', backref='project', lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='project', lazy='dynamic')

    @property
    def total_drawings(self):
        return self.drawings.count()

    @property
    def approved_drawings(self):
        return self.drawings.filter_by(status='approved').count()

    @property
    def pending_drawings(self):
        return self.drawings.filter(Drawing.status.in_(['pending', 'in_review'])).count()

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'project_number': self.project_number,
            'address': self.address,
            'city': self.city,
            'county': self.county,
            'zip_code': self.zip_code,
            'project_type': self.project_type,
            'status': self.status,
            'jurisdiction': self.jurisdiction,
            'requires_seismic_review': self.requires_seismic_review,
            'requires_accessibility_review': self.requires_accessibility_review,
            'requires_title24_compliance': self.requires_title24_compliance,
            'submission_date': self.submission_date.isoformat() if self.submission_date else None,
            'review_due_date': self.review_due_date.isoformat() if self.review_due_date else None,
            'completion_date': self.completion_date.isoformat() if self.completion_date else None,
            'total_drawings': self.total_drawings,
            'approved_drawings': self.approved_drawings,
            'pending_drawings': self.pending_drawings,
            'submitter': self.submitter.to_dict() if self.submitter else None,
            'assigned_reviewer': self.assigned_reviewer.to_dict() if self.assigned_reviewer else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<Project {self.project_number}: {self.name}>'