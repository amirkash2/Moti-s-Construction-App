from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from ..models.user import User
from ..models.drawing import Drawing
from ..models.review import Review, ReviewComment
from .. import db

reviews_bp = Blueprint('reviews', __name__)

@reviews_bp.route('/', methods=['POST'])
@jwt_required()
def create_review():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if user.role not in ['admin', 'reviewer']:
            return jsonify({'error': 'Not authorized to create reviews'}), 403

        data = request.get_json()

        if not data.get('drawing_id'):
            return jsonify({'error': 'Drawing ID is required'}), 400

        drawing = Drawing.query.get(data['drawing_id'])
        if not drawing:
            return jsonify({'error': 'Drawing not found'}), 404

        # Check if review already exists for this drawing
        existing_review = Review.query.filter_by(
            drawing_id=drawing.id,
            reviewer_id=current_user_id
        ).first()

        if existing_review:
            return jsonify({'error': 'Review already exists for this drawing'}), 400

        # Create review
        review = Review(
            project_id=drawing.project_id,
            drawing_id=drawing.id,
            reviewer_id=current_user_id,
            status=data.get('status', 'in_progress'),
            overall_rating=data.get('overall_rating'),
            summary=data.get('summary', ''),
            recommendations=data.get('recommendations', ''),
            code_compliant=data.get('code_compliant'),
            seismic_compliant=data.get('seismic_compliant'),
            accessibility_compliant=data.get('accessibility_compliant')
        )

        db.session.add(review)
        db.session.flush()  # Get the review ID

        # Add comments if provided
        comments = data.get('comments', [])
        for comment_data in comments:
            comment = ReviewComment(
                review_id=review.id,
                author_id=current_user_id,
                comment_text=comment_data['comment_text'],
                severity=comment_data.get('severity', 'minor'),
                category=comment_data.get('category'),
                x_position=comment_data.get('x_position'),
                y_position=comment_data.get('y_position'),
                page_number=comment_data.get('page_number', 1),
                code_reference=comment_data.get('code_reference', '')
            )
            db.session.add(comment)

        # Update drawing status based on review
        if review.status == 'approved':
            drawing.status = 'approved'
        elif review.status == 'approved_with_comments':
            drawing.status = 'approved_with_comments'
        elif review.status == 'revisions_required':
            drawing.status = 'revisions_required'
        elif review.status == 'rejected':
            drawing.status = 'rejected'

        drawing.reviewed_at = datetime.utcnow()

        db.session.commit()

        return jsonify({
            'message': 'Review created successfully',
            'review': review.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create review: {str(e)}'}), 500

@reviews_bp.route('/<int:review_id>', methods=['GET'])
@jwt_required()
def get_review(review_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        review = Review.query.get(review_id)
        if not review:
            return jsonify({'error': 'Review not found'}), 404

        # Check permissions
        project = review.project
        can_view = (
            user.role in ['admin', 'reviewer'] or
            project.submitter_id == user.id or
            review.reviewer_id == user.id
        )

        if not can_view:
            return jsonify({'error': 'Not authorized to view this review'}), 403

        # Include comments
        review_dict = review.to_dict()
        review_dict['comments'] = [comment.to_dict() for comment in review.comments]

        return jsonify({'review': review_dict})

    except Exception as e:
        return jsonify({'error': 'Failed to get review'}), 500

@reviews_bp.route('/<int:review_id>', methods=['PUT'])
@jwt_required()
def update_review(review_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        review = Review.query.get(review_id)
        if not review:
            return jsonify({'error': 'Review not found'}), 404

        # Check permissions (only reviewer can update their own review)
        if user.role not in ['admin'] and review.reviewer_id != current_user_id:
            return jsonify({'error': 'Not authorized to update this review'}), 403

        data = request.get_json()

        # Update allowed fields
        allowed_fields = [
            'status', 'overall_rating', 'summary', 'recommendations',
            'code_compliant', 'seismic_compliant', 'accessibility_compliant'
        ]

        for field in allowed_fields:
            if field in data:
                setattr(review, field, data[field])

        # Mark as completed if status is final
        if review.status in ['approved', 'approved_with_comments', 'revisions_required', 'rejected']:
            review.completed_at = datetime.utcnow()

            # Update drawing status
            drawing = review.drawing
            if review.status == 'approved':
                drawing.status = 'approved'
            elif review.status == 'approved_with_comments':
                drawing.status = 'approved_with_comments'
            elif review.status == 'revisions_required':
                drawing.status = 'revisions_required'
            elif review.status == 'rejected':
                drawing.status = 'rejected'

            drawing.reviewed_at = datetime.utcnow()

        review.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'message': 'Review updated successfully',
            'review': review.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update review'}), 500

@reviews_bp.route('/<int:review_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(review_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        review = Review.query.get(review_id)
        if not review:
            return jsonify({'error': 'Review not found'}), 404

        # Check permissions
        if user.role not in ['admin'] and review.reviewer_id != current_user_id:
            return jsonify({'error': 'Not authorized to add comments to this review'}), 403

        data = request.get_json()

        if not data.get('comment_text'):
            return jsonify({'error': 'Comment text is required'}), 400

        comment = ReviewComment(
            review_id=review_id,
            author_id=current_user_id,
            comment_text=data['comment_text'],
            severity=data.get('severity', 'minor'),
            category=data.get('category'),
            x_position=data.get('x_position'),
            y_position=data.get('y_position'),
            page_number=data.get('page_number', 1),
            code_reference=data.get('code_reference', '')
        )

        db.session.add(comment)
        db.session.commit()

        return jsonify({
            'message': 'Comment added successfully',
            'comment': comment.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to add comment'}), 500

@reviews_bp.route('/comments/<int:comment_id>', methods=['PUT'])
@jwt_required()
def update_comment(comment_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        comment = ReviewComment.query.get(comment_id)
        if not comment:
            return jsonify({'error': 'Comment not found'}), 404

        # Check permissions (only comment author can update)
        if user.role not in ['admin'] and comment.author_id != current_user_id:
            return jsonify({'error': 'Not authorized to update this comment'}), 403

        data = request.get_json()

        # Update allowed fields
        allowed_fields = [
            'comment_text', 'severity', 'category', 'x_position', 'y_position',
            'page_number', 'code_reference', 'is_resolved', 'resolution_note'
        ]

        for field in allowed_fields:
            if field in data:
                setattr(comment, field, data[field])

        # Set resolution timestamp and user
        if data.get('is_resolved') and not comment.resolved_at:
            comment.resolved_at = datetime.utcnow()
            comment.resolved_by_id = current_user_id

        comment.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'message': 'Comment updated successfully',
            'comment': comment.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update comment'}), 500

@reviews_bp.route('/drawing/<int:drawing_id>', methods=['GET'])
@jwt_required()
def get_drawing_reviews(drawing_id):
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
            return jsonify({'error': 'Not authorized to view reviews for this drawing'}), 403

        reviews = Review.query.filter_by(drawing_id=drawing_id).order_by(
            Review.created_at.desc()
        ).all()

        reviews_data = []
        for review in reviews:
            review_dict = review.to_dict()
            review_dict['comments'] = [comment.to_dict() for comment in review.comments]
            reviews_data.append(review_dict)

        return jsonify({'reviews': reviews_data})

    except Exception as e:
        return jsonify({'error': 'Failed to get reviews'}), 500