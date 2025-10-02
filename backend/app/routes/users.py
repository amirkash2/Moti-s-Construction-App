from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..models.user import User
from .. import db

users_bp = Blueprint('users', __name__)

@users_bp.route('/', methods=['GET'])
@jwt_required()
def get_users():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        # Only admins and reviewers can see other users
        if user.role not in ['admin', 'reviewer']:
            return jsonify({'error': 'Not authorized'}), 403

        role = request.args.get('role')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        query = User.query.filter_by(is_active=True)

        if role:
            query = query.filter(User.role == role)

        # Order by name
        query = query.order_by(User.first_name, User.last_name)

        # Paginate
        users_paginated = query.paginate(
            page=page, per_page=per_page, error_out=False
        )

        return jsonify({
            'users': [u.to_dict() for u in users_paginated.items],
            'total': users_paginated.total,
            'pages': users_paginated.pages,
            'current_page': page,
            'has_next': users_paginated.has_next,
            'has_prev': users_paginated.has_prev
        })

    except Exception as e:
        return jsonify({'error': 'Failed to get users'}), 500

@users_bp.route('/reviewers', methods=['GET'])
@jwt_required()
def get_reviewers():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        # Only allow admins and reviewers to see reviewer list
        if user.role not in ['admin', 'reviewer']:
            return jsonify({'error': 'Not authorized'}), 403

        reviewers = User.query.filter_by(
            role='reviewer',
            is_active=True
        ).order_by(User.first_name, User.last_name).all()

        return jsonify({
            'reviewers': [reviewer.to_dict() for reviewer in reviewers]
        })

    except Exception as e:
        return jsonify({'error': 'Failed to get reviewers'}), 500

@users_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)

        # Users can only see their own profile unless admin
        if current_user.role != 'admin' and current_user_id != user_id:
            return jsonify({'error': 'Not authorized'}), 403

        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        return jsonify({'user': user.to_dict()})

    except Exception as e:
        return jsonify({'error': 'Failed to get user'}), 500

@users_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)

        # Users can only update their own profile, admins can update anyone
        if current_user.role != 'admin' and current_user_id != user_id:
            return jsonify({'error': 'Not authorized'}), 403

        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        data = request.get_json()

        # Define allowed fields based on role
        if current_user.role == 'admin':
            allowed_fields = [
                'first_name', 'last_name', 'email', 'role', 'company',
                'phone', 'license_number', 'is_active'
            ]
        else:
            allowed_fields = [
                'first_name', 'last_name', 'company', 'phone', 'license_number'
            ]

        # Check if email is being changed and is unique
        if 'email' in data and data['email'] != user.email:
            existing_user = User.query.filter_by(email=data['email'].lower()).first()
            if existing_user:
                return jsonify({'error': 'Email already in use'}), 400

        # Update allowed fields
        for field in allowed_fields:
            if field in data:
                if field == 'email':
                    setattr(user, field, data[field].lower())
                else:
                    setattr(user, field, data[field])

        db.session.commit()

        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update user'}), 500

@users_bp.route('/<int:user_id>/deactivate', methods=['POST'])
@jwt_required()
def deactivate_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)

        # Only admins can deactivate users
        if current_user.role != 'admin':
            return jsonify({'error': 'Not authorized'}), 403

        # Can't deactivate yourself
        if current_user_id == user_id:
            return jsonify({'error': 'Cannot deactivate your own account'}), 400

        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        user.is_active = False
        db.session.commit()

        return jsonify({'message': 'User deactivated successfully'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to deactivate user'}), 500

@users_bp.route('/<int:user_id>/activate', methods=['POST'])
@jwt_required()
def activate_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)

        # Only admins can activate users
        if current_user.role != 'admin':
            return jsonify({'error': 'Not authorized'}), 403

        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        user.is_active = True
        db.session.commit()

        return jsonify({'message': 'User activated successfully'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to activate user'}), 500