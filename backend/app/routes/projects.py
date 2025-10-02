from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from ..models.user import User
from ..models.project import Project
from .. import db

projects_bp = Blueprint('projects', __name__)

@projects_bp.route('/', methods=['POST'])
@jwt_required()
def create_project():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        data = request.get_json()

        # Validate required fields
        required_fields = ['name', 'project_number']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        # Check if project number already exists
        if Project.query.filter_by(project_number=data['project_number']).first():
            return jsonify({'error': 'Project number already exists'}), 400

        # Create project
        project = Project(
            name=data['name'],
            description=data.get('description', ''),
            project_number=data['project_number'],
            address=data.get('address', ''),
            city=data.get('city', ''),
            county=data.get('county', ''),
            zip_code=data.get('zip_code', ''),
            project_type=data.get('project_type'),
            jurisdiction=data.get('jurisdiction', ''),
            submitter_id=current_user_id,
            requires_seismic_review=data.get('requires_seismic_review', True),
            requires_accessibility_review=data.get('requires_accessibility_review', True),
            requires_title24_compliance=data.get('requires_title24_compliance', True),
            review_due_date=datetime.fromisoformat(data['review_due_date']) if data.get('review_due_date') else None
        )

        # Assign reviewer if specified and user has permission
        if data.get('assigned_reviewer_id') and user.role in ['admin', 'reviewer']:
            reviewer = User.query.filter_by(id=data['assigned_reviewer_id'], role='reviewer').first()
            if reviewer:
                project.assigned_reviewer_id = reviewer.id

        db.session.add(project)
        db.session.commit()

        return jsonify({
            'message': 'Project created successfully',
            'project': project.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create project: {str(e)}'}), 500

@projects_bp.route('/', methods=['GET'])
@jwt_required()
def get_projects():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        # Get query parameters
        status = request.args.get('status')
        project_type = request.args.get('project_type')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        # Build base query based on user role
        if user.role == 'admin':
            query = Project.query
        elif user.role == 'reviewer':
            query = Project.query.filter(
                db.or_(
                    Project.assigned_reviewer_id == user.id,
                    Project.assigned_reviewer_id.is_(None)  # Unassigned projects
                )
            )
        else:  # submitter
            query = Project.query.filter_by(submitter_id=user.id)

        # Apply filters
        if status:
            query = query.filter(Project.status == status)
        if project_type:
            query = query.filter(Project.project_type == project_type)

        # Order by creation date (newest first)
        query = query.order_by(Project.created_at.desc())

        # Paginate
        projects_paginated = query.paginate(
            page=page, per_page=per_page, error_out=False
        )

        return jsonify({
            'projects': [project.to_dict() for project in projects_paginated.items],
            'total': projects_paginated.total,
            'pages': projects_paginated.pages,
            'current_page': page,
            'has_next': projects_paginated.has_next,
            'has_prev': projects_paginated.has_prev
        })

    except Exception as e:
        return jsonify({'error': 'Failed to get projects'}), 500

@projects_bp.route('/<int:project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        project = Project.query.get(project_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404

        # Check permissions
        if user.role not in ['admin', 'reviewer'] and \
           project.submitter_id != user.id and \
           project.assigned_reviewer_id != user.id:
            return jsonify({'error': 'Not authorized to view this project'}), 403

        return jsonify({'project': project.to_dict()})

    except Exception as e:
        return jsonify({'error': 'Failed to get project'}), 500

@projects_bp.route('/<int:project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        project = Project.query.get(project_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404

        # Check permissions
        can_edit = (
            user.role == 'admin' or
            (user.role == 'reviewer' and project.assigned_reviewer_id == user.id) or
            (user.role == 'submitter' and project.submitter_id == user.id)
        )

        if not can_edit:
            return jsonify({'error': 'Not authorized to update this project'}), 403

        data = request.get_json()

        # Update allowed fields based on role
        if user.role == 'admin':
            allowed_fields = [
                'name', 'description', 'address', 'city', 'county', 'zip_code',
                'project_type', 'status', 'jurisdiction', 'assigned_reviewer_id',
                'requires_seismic_review', 'requires_accessibility_review',
                'requires_title24_compliance', 'review_due_date'
            ]
        elif user.role == 'reviewer':
            allowed_fields = [
                'status', 'review_due_date', 'completion_date',
                'requires_seismic_review', 'requires_accessibility_review',
                'requires_title24_compliance'
            ]
        else:  # submitter
            allowed_fields = [
                'name', 'description', 'address', 'city', 'county', 'zip_code',
                'project_type', 'jurisdiction'
            ]

        for field in allowed_fields:
            if field in data:
                if field in ['review_due_date', 'completion_date'] and data[field]:
                    setattr(project, field, datetime.fromisoformat(data[field]))
                elif field == 'assigned_reviewer_id' and data[field]:
                    reviewer = User.query.filter_by(id=data[field], role='reviewer').first()
                    if reviewer:
                        setattr(project, field, data[field])
                else:
                    setattr(project, field, data[field])

        project.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'message': 'Project updated successfully',
            'project': project.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update project'}), 500

@projects_bp.route('/<int:project_id>/assign', methods=['POST'])
@jwt_required()
def assign_reviewer(project_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if user.role not in ['admin', 'reviewer']:
            return jsonify({'error': 'Not authorized to assign reviewers'}), 403

        project = Project.query.get(project_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404

        data = request.get_json()
        reviewer_id = data.get('reviewer_id')

        if reviewer_id:
            reviewer = User.query.filter_by(id=reviewer_id, role='reviewer').first()
            if not reviewer:
                return jsonify({'error': 'Reviewer not found'}), 404
            project.assigned_reviewer_id = reviewer_id
        else:
            project.assigned_reviewer_id = None

        project.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'message': 'Reviewer assigned successfully',
            'project': project.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to assign reviewer'}), 500

@projects_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if user.role == 'admin':
            total_projects = Project.query.count()
            pending_reviews = Project.query.filter_by(status='in_review').count()
            approved_projects = Project.query.filter_by(status='approved').count()
            rejected_projects = Project.query.filter_by(status='rejected').count()
        elif user.role == 'reviewer':
            total_projects = Project.query.filter_by(assigned_reviewer_id=user.id).count()
            pending_reviews = Project.query.filter_by(
                assigned_reviewer_id=user.id, status='in_review'
            ).count()
            approved_projects = Project.query.filter_by(
                assigned_reviewer_id=user.id, status='approved'
            ).count()
            rejected_projects = Project.query.filter_by(
                assigned_reviewer_id=user.id, status='rejected'
            ).count()
        else:  # submitter
            total_projects = Project.query.filter_by(submitter_id=user.id).count()
            pending_reviews = Project.query.filter_by(
                submitter_id=user.id, status='in_review'
            ).count()
            approved_projects = Project.query.filter_by(
                submitter_id=user.id, status='approved'
            ).count()
            rejected_projects = Project.query.filter_by(
                submitter_id=user.id, status='rejected'
            ).count()

        # Get recent projects
        recent_query = Project.query
        if user.role == 'reviewer':
            recent_query = recent_query.filter_by(assigned_reviewer_id=user.id)
        elif user.role == 'submitter':
            recent_query = recent_query.filter_by(submitter_id=user.id)

        recent_projects = recent_query.order_by(
            Project.updated_at.desc()
        ).limit(5).all()

        return jsonify({
            'stats': {
                'total_projects': total_projects,
                'pending_reviews': pending_reviews,
                'approved_projects': approved_projects,
                'rejected_projects': rejected_projects
            },
            'recent_projects': [project.to_dict() for project in recent_projects]
        })

    except Exception as e:
        return jsonify({'error': 'Failed to get dashboard data'}), 500