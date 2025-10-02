from datetime import datetime
from .. import db

class Review(db.Model):
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)

    # References
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    drawing_id = db.Column(db.Integer, db.ForeignKey('drawings.id'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Review details
    status = db.Column(db.Enum(
        'in_progress', 'approved', 'approved_with_comments',
        'revisions_required', 'rejected', name='review_status'
    ), default='in_progress')

    overall_rating = db.Column(db.Enum(
        'excellent', 'good', 'acceptable', 'needs_improvement', 'unacceptable', name='review_ratings'
    ))

    # Review summary
    summary = db.Column(db.Text)
    recommendations = db.Column(db.Text)

    # Compliance flags
    code_compliant = db.Column(db.Boolean)
    seismic_compliant = db.Column(db.Boolean)
    accessibility_compliant = db.Column(db.Boolean)

    # Timestamps
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    comments = db.relationship('ReviewComment', backref='review', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def critical_comments_count(self):
        return self.comments.filter_by(severity='critical').count()

    @property
    def major_comments_count(self):
        return self.comments.filter_by(severity='major').count()

    @property
    def minor_comments_count(self):
        return self.comments.filter_by(severity='minor').count()

    @property
    def total_comments_count(self):
        return self.comments.count()

    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'drawing_id': self.drawing_id,
            'status': self.status,
            'overall_rating': self.overall_rating,
            'summary': self.summary,
            'recommendations': self.recommendations,
            'code_compliant': self.code_compliant,
            'seismic_compliant': self.seismic_compliant,
            'accessibility_compliant': self.accessibility_compliant,
            'started_at': self.started_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'reviewer': self.reviewer.to_dict() if self.reviewer else None,
            'critical_comments': self.critical_comments_count,
            'major_comments': self.major_comments_count,
            'minor_comments': self.minor_comments_count,
            'total_comments': self.total_comments_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<Review {self.id} - Drawing {self.drawing_id}>'


class ReviewComment(db.Model):
    __tablename__ = 'review_comments'

    id = db.Column(db.Integer, primary_key=True)

    # References
    review_id = db.Column(db.Integer, db.ForeignKey('reviews.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Comment content
    comment_text = db.Column(db.Text, nullable=False)
    severity = db.Column(db.Enum(
        'critical', 'major', 'minor', 'note', name='comment_severity'
    ), default='minor')

    category = db.Column(db.Enum(
        'code_violation', 'design_issue', 'missing_information', 'clarification',
        'recommendation', 'seismic', 'accessibility', 'structural', 'general',
        name='comment_categories'
    ))

    # Position on drawing (for markup)
    x_position = db.Column(db.Float)  # X coordinate on drawing
    y_position = db.Column(db.Float)  # Y coordinate on drawing
    page_number = db.Column(db.Integer, default=1)

    # Status tracking
    is_resolved = db.Column(db.Boolean, default=False)
    resolution_note = db.Column(db.Text)
    resolved_at = db.Column(db.DateTime)
    resolved_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Related code sections
    code_reference = db.Column(db.String(255))  # CBC section reference

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    resolved_by = db.relationship('User', foreign_keys=[resolved_by_id])

    def to_dict(self):
        return {
            'id': self.id,
            'review_id': self.review_id,
            'comment_text': self.comment_text,
            'severity': self.severity,
            'category': self.category,
            'x_position': self.x_position,
            'y_position': self.y_position,
            'page_number': self.page_number,
            'is_resolved': self.is_resolved,
            'resolution_note': self.resolution_note,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'code_reference': self.code_reference,
            'author': self.author.to_dict() if self.author else None,
            'resolved_by': self.resolved_by.to_dict() if self.resolved_by else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<ReviewComment {self.id} - {self.severity}>'