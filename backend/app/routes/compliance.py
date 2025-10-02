from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..models.user import User
from ..models.drawing import Drawing
from ..models.compliance import ComplianceRule, ComplianceCheck
from ..services.compliance_checker import ComplianceChecker
from .. import db

compliance_bp = Blueprint('compliance', __name__)

@compliance_bp.route('/rules', methods=['GET'])
@jwt_required()
def get_compliance_rules():
    try:
        category = request.args.get('category')
        project_type = request.args.get('project_type')
        discipline = request.args.get('discipline')

        query = ComplianceRule.query.filter_by(is_active=True)

        if category:
            query = query.filter(ComplianceRule.category == category)

        # Filter by project type and discipline if specified
        if project_type:
            query = query.filter(
                db.or_(
                    ComplianceRule.applies_to_project_types.is_(None),
                    ComplianceRule.applies_to_project_types.contains([project_type])
                )
            )

        if discipline:
            query = query.filter(
                db.or_(
                    ComplianceRule.applies_to_disciplines.is_(None),
                    ComplianceRule.applies_to_disciplines.contains([discipline])
                )
            )

        rules = query.order_by(ComplianceRule.code_section).all()

        return jsonify({
            'rules': [rule.to_dict() for rule in rules]
        })

    except Exception as e:
        return jsonify({'error': 'Failed to get compliance rules'}), 500

@compliance_bp.route('/check/<int:drawing_id>', methods=['POST'])
@jwt_required()
def run_compliance_check(drawing_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if user.role not in ['admin', 'reviewer']:
            return jsonify({'error': 'Not authorized to run compliance checks'}), 403

        drawing = Drawing.query.get(drawing_id)
        if not drawing:
            return jsonify({'error': 'Drawing not found'}), 404

        # Run automated compliance checks
        checker = ComplianceChecker()
        results = checker.check_drawing(drawing)

        return jsonify({
            'message': 'Compliance check completed',
            'results': results,
            'summary': {
                'total_checks': len(results),
                'passed': len([r for r in results if r['status'] == 'pass']),
                'failed': len([r for r in results if r['status'] == 'fail']),
                'warnings': len([r for r in results if r['status'] == 'warning']),
                'needs_review': len([r for r in results if r['status'] == 'needs_review'])
            }
        })

    except Exception as e:
        return jsonify({'error': f'Failed to run compliance check: {str(e)}'}), 500

@compliance_bp.route('/checks/<int:drawing_id>', methods=['GET'])
@jwt_required()
def get_drawing_compliance_checks(drawing_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        drawing = Drawing.query.get(drawing_id)
        if not drawing:
            return jsonify({'error': 'Drawing not found'}), 404

        # Check permissions
        project = drawing.project
        can_view = (
            user.role in ['admin', 'reviewer'] or
            project.submitter_id == user.id or
            project.assigned_reviewer_id == user.id
        )

        if not can_view:
            return jsonify({'error': 'Not authorized to view compliance checks'}), 403

        checks = ComplianceCheck.query.filter_by(drawing_id=drawing_id).order_by(
            ComplianceCheck.checked_at.desc()
        ).all()

        return jsonify({
            'checks': [check.to_dict() for check in checks]
        })

    except Exception as e:
        return jsonify({'error': 'Failed to get compliance checks'}), 500

@compliance_bp.route('/checks/<int:check_id>', methods=['PUT'])
@jwt_required()
def update_compliance_check(check_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if user.role not in ['admin', 'reviewer']:
            return jsonify({'error': 'Not authorized to update compliance checks'}), 403

        check = ComplianceCheck.query.get(check_id)
        if not check:
            return jsonify({'error': 'Compliance check not found'}), 404

        data = request.get_json()

        # Manual review fields
        if 'reviewer_override' in data:
            check.reviewer_override = data['reviewer_override']
            check.manually_reviewed = True
            check.reviewed_by_id = current_user_id
            check.reviewed_at = db.func.now()

        if 'reviewer_notes' in data:
            check.reviewer_notes = data['reviewer_notes']

        db.session.commit()

        return jsonify({
            'message': 'Compliance check updated successfully',
            'check': check.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update compliance check'}), 500

@compliance_bp.route('/rules', methods=['POST'])
@jwt_required()
def create_compliance_rule():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if user.role != 'admin':
            return jsonify({'error': 'Not authorized to create compliance rules'}), 403

        data = request.get_json()

        # Validate required fields
        required_fields = ['code_section', 'title', 'description']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        rule = ComplianceRule(
            code_section=data['code_section'],
            title=data['title'],
            description=data['description'],
            category=data.get('category'),
            applies_to_project_types=data.get('applies_to_project_types'),
            applies_to_disciplines=data.get('applies_to_disciplines'),
            severity_level=data.get('severity_level', 'major'),
            california_specific=data.get('california_specific', True),
            seismic_zone_4_required=data.get('seismic_zone_4_required', False),
            title24_related=data.get('title24_related', False),
            check_criteria=data.get('check_criteria', {})
        )

        db.session.add(rule)
        db.session.commit()

        return jsonify({
            'message': 'Compliance rule created successfully',
            'rule': rule.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create compliance rule'}), 500

@compliance_bp.route('/california-codes', methods=['GET'])
@jwt_required()
def get_california_codes():
    try:
        # Return common California building code sections for quick reference
        codes = {
            'structural': [
                {'section': 'CBC 1613', 'title': 'Earthquake Loads', 'description': 'Seismic design requirements'},
                {'section': 'CBC 1807', 'title': 'Foundation Design', 'description': 'Foundation and soil requirements'},
                {'section': 'CBC 2306', 'title': 'Wood Construction', 'description': 'Wood framing requirements'},
            ],
            'seismic': [
                {'section': 'CBC 1613.1', 'title': 'General Seismic Requirements', 'description': 'Basic seismic design criteria'},
                {'section': 'CBC 1616', 'title': 'Site Ground Motion', 'description': 'Site-specific ground motion analysis'},
                {'section': 'ASCE 7-16', 'title': 'Minimum Design Loads', 'description': 'Seismic load calculations'},
            ],
            'accessibility': [
                {'section': 'CBC 11B-201', 'title': 'Application', 'description': 'Accessibility compliance requirements'},
                {'section': 'CBC 11B-206', 'title': 'Accessible Routes', 'description': 'Path of travel requirements'},
                {'section': 'CBC 11B-213', 'title': 'Toilet Facilities', 'description': 'Accessible restroom requirements'},
            ],
            'fire_safety': [
                {'section': 'CBC 503', 'title': 'Fire Districts', 'description': 'Fire district requirements'},
                {'section': 'CBC 705', 'title': 'Fire Walls', 'description': 'Fire separation requirements'},
                {'section': 'CBC 1006', 'title': 'Number of Exits', 'description': 'Egress requirements'},
            ],
            'energy': [
                {'section': 'Title 24 Part 6', 'title': 'Energy Efficiency', 'description': 'Building energy efficiency standards'},
                {'section': 'Title 24 Part 11', 'title': 'Green Building', 'description': 'CALGreen requirements'},
            ]
        }

        return jsonify({'codes': codes})

    except Exception as e:
        return jsonify({'error': 'Failed to get California codes'}), 500