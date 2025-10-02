from datetime import datetime
from .. import db

class ComplianceRule(db.Model):
    __tablename__ = 'compliance_rules'

    id = db.Column(db.Integer, primary_key=True)
    code_section = db.Column(db.String(50), nullable=False)  # e.g., "CBC 1613.1"
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.Enum(
        'structural', 'seismic', 'accessibility', 'fire_safety',
        'mechanical', 'electrical', 'plumbing', 'energy', 'general',
        name='rule_categories'
    ))

    # Rule parameters
    applies_to_project_types = db.Column(db.JSON)  # List of project types
    applies_to_disciplines = db.Column(db.JSON)    # List of disciplines
    severity_level = db.Column(db.Enum(
        'critical', 'major', 'minor', name='rule_severity'
    ), default='major')

    # California specific
    california_specific = db.Column(db.Boolean, default=True)
    seismic_zone_4_required = db.Column(db.Boolean, default=False)
    title24_related = db.Column(db.Boolean, default=False)

    # Rule logic (simplified - in production would be more complex)
    check_criteria = db.Column(db.JSON)  # JSON object defining what to check

    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'code_section': self.code_section,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'applies_to_project_types': self.applies_to_project_types,
            'applies_to_disciplines': self.applies_to_disciplines,
            'severity_level': self.severity_level,
            'california_specific': self.california_specific,
            'seismic_zone_4_required': self.seismic_zone_4_required,
            'title24_related': self.title24_related,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<ComplianceRule {self.code_section}: {self.title}>'


class ComplianceCheck(db.Model):
    __tablename__ = 'compliance_checks'

    id = db.Column(db.Integer, primary_key=True)

    # References
    drawing_id = db.Column(db.Integer, db.ForeignKey('drawings.id'), nullable=False)
    rule_id = db.Column(db.Integer, db.ForeignKey('compliance_rules.id'), nullable=False)

    # Check results
    status = db.Column(db.Enum(
        'pass', 'fail', 'warning', 'needs_review', 'not_applicable',
        name='check_status'
    ))

    confidence_score = db.Column(db.Float)  # 0.0 to 1.0 confidence in automated check

    # Details
    findings = db.Column(db.Text)  # Description of what was found
    recommendations = db.Column(db.Text)  # Suggested actions
    auto_generated = db.Column(db.Boolean, default=True)  # Whether check was automated

    # Manual override
    manually_reviewed = db.Column(db.Boolean, default=False)
    reviewer_override = db.Column(db.Enum(
        'confirm_pass', 'confirm_fail', 'override_pass', 'override_fail',
        name='reviewer_override'
    ))
    reviewer_notes = db.Column(db.Text)
    reviewed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Timestamps
    checked_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    rule = db.relationship('ComplianceRule', backref='checks')
    reviewed_by = db.relationship('User', foreign_keys=[reviewed_by_id])

    @property
    def final_status(self):
        """Returns the final status considering manual overrides"""
        if self.manually_reviewed and self.reviewer_override:
            if self.reviewer_override in ['confirm_pass', 'override_pass']:
                return 'pass'
            elif self.reviewer_override in ['confirm_fail', 'override_fail']:
                return 'fail'
        return self.status

    def to_dict(self):
        return {
            'id': self.id,
            'drawing_id': self.drawing_id,
            'status': self.status,
            'final_status': self.final_status,
            'confidence_score': self.confidence_score,
            'findings': self.findings,
            'recommendations': self.recommendations,
            'auto_generated': self.auto_generated,
            'manually_reviewed': self.manually_reviewed,
            'reviewer_override': self.reviewer_override,
            'reviewer_notes': self.reviewer_notes,
            'checked_at': self.checked_at.isoformat(),
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'rule': self.rule.to_dict() if self.rule else None,
            'reviewed_by': self.reviewed_by.to_dict() if self.reviewed_by else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<ComplianceCheck {self.id} - {self.status}>'