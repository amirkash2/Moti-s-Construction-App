from datetime import datetime
from .. import db

class Drawing(db.Model):
    __tablename__ = 'drawings'

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.Enum('dwg', 'dxf', 'pdf', name='file_types'), nullable=False)
    file_size = db.Column(db.BigInteger)  # Size in bytes

    # Drawing metadata
    drawing_number = db.Column(db.String(100))
    drawing_title = db.Column(db.String(255))
    discipline = db.Column(db.Enum(
        'architectural', 'structural', 'mechanical', 'electrical', 'plumbing',
        'civil', 'landscape', 'fire_protection', name='disciplines'
    ))
    scale = db.Column(db.String(20))
    revision = db.Column(db.String(10), default='A')
    sheet_number = db.Column(db.String(20))

    # Status tracking
    status = db.Column(db.Enum(
        'pending', 'in_review', 'approved', 'approved_with_comments',
        'revisions_required', 'rejected', name='drawing_status'
    ), default='pending')

    # Relationships
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    uploaded_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Dates
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Extracted content for search
    extracted_text = db.Column(db.Text)  # For PDF text extraction
    cad_layers = db.Column(db.JSON)  # For CAD layer information

    # Compliance flags
    has_compliance_issues = db.Column(db.Boolean, default=False)
    requires_structural_review = db.Column(db.Boolean, default=False)
    requires_seismic_analysis = db.Column(db.Boolean, default=False)

    # Relationships
    uploaded_by = db.relationship('User', foreign_keys=[uploaded_by_id])
    reviews = db.relationship('Review', backref='drawing', lazy='dynamic')
    compliance_checks = db.relationship('ComplianceCheck', backref='drawing', lazy='dynamic')

    @property
    def latest_review(self):
        return self.reviews.order_by(Review.created_at.desc()).first()

    @property
    def review_comments_count(self):
        if self.latest_review:
            return self.latest_review.comments.count()
        return 0

    def to_dict(self):
        latest_review = self.latest_review
        return {
            'id': self.id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'drawing_number': self.drawing_number,
            'drawing_title': self.drawing_title,
            'discipline': self.discipline,
            'scale': self.scale,
            'revision': self.revision,
            'sheet_number': self.sheet_number,
            'status': self.status,
            'project_id': self.project_id,
            'has_compliance_issues': self.has_compliance_issues,
            'requires_structural_review': self.requires_structural_review,
            'requires_seismic_analysis': self.requires_seismic_analysis,
            'uploaded_at': self.uploaded_at.isoformat(),
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'uploaded_by': self.uploaded_by.to_dict() if self.uploaded_by else None,
            'review_comments_count': self.review_comments_count,
            'latest_review_id': latest_review.id if latest_review else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<Drawing {self.drawing_number}: {self.filename}>'