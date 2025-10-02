import os
import uuid
from flask import Blueprint, request, jsonify, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from datetime import datetime

from ..models.user import User
from ..models.project import Project
from ..models.drawing import Drawing
from ..services.file_processor import FileProcessor
from .. import db

drawings_bp = Blueprint('drawings', __name__)

ALLOWED_EXTENSIONS = {'dwg', 'dxf', 'pdf'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@drawings_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_drawings():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if not user:
            return jsonify({'error': 'User not found'}), 404

        project_id = request.form.get('project_id')
        if not project_id:
            return jsonify({'error': 'Project ID is required'}), 400

        project = Project.query.get(project_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404

        # Check permissions
        if user.role not in ['admin', 'reviewer'] and project.submitter_id != user.id:
            return jsonify({'error': 'Not authorized to upload to this project'}), 403

        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400

        files = request.files.getlist('files')
        uploaded_drawings = []

        for file in files:
            if file.filename == '':
                continue

            if file and allowed_file(file.filename):
                # Generate unique filename
                filename = secure_filename(file.filename)
                unique_filename = f"{uuid.uuid4()}_{filename}"

                # Determine file type and subdirectory
                file_ext = filename.rsplit('.', 1)[1].lower()
                upload_dir = os.path.join('uploads', file_ext)
                os.makedirs(upload_dir, exist_ok=True)

                file_path = os.path.join(upload_dir, unique_filename)

                # Save file
                file.save(file_path)
                file_size = os.path.getsize(file_path)

                # Create drawing record
                drawing = Drawing(
                    filename=unique_filename,
                    original_filename=filename,
                    file_path=file_path,
                    file_type=file_ext,
                    file_size=file_size,
                    project_id=project_id,
                    uploaded_by_id=current_user_id,
                    drawing_number=request.form.get(f'drawing_number_{files.index(file)}', ''),
                    drawing_title=request.form.get(f'drawing_title_{files.index(file)}', ''),
                    discipline=request.form.get(f'discipline_{files.index(file)}', ''),
                    scale=request.form.get(f'scale_{files.index(file)}', ''),
                    revision=request.form.get(f'revision_{files.index(file)}', 'A'),
                    sheet_number=request.form.get(f'sheet_number_{files.index(file)}', '')
                )

                db.session.add(drawing)
                db.session.flush()  # Get the ID

                # Process file in background (extract metadata, run compliance checks)
                try:
                    FileProcessor.process_drawing(drawing)
                except Exception as e:
                    # Log error but don't fail the upload
                    print(f"Error processing file {filename}: {str(e)}")

                uploaded_drawings.append(drawing.to_dict())

        db.session.commit()

        return jsonify({
            'message': f'Uploaded {len(uploaded_drawings)} drawings successfully',
            'drawings': uploaded_drawings
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500

@drawings_bp.route('/<int:drawing_id>', methods=['GET'])
@jwt_required()
def get_drawing(drawing_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        drawing = Drawing.query.get(drawing_id)
        if not drawing:
            return jsonify({'error': 'Drawing not found'}), 404

        # Check permissions
        project = drawing.project
        if user.role not in ['admin', 'reviewer'] and \
           project.submitter_id != user.id and \
           project.assigned_reviewer_id != user.id:
            return jsonify({'error': 'Not authorized to view this drawing'}), 403

        return jsonify({'drawing': drawing.to_dict()})

    except Exception as e:
        return jsonify({'error': 'Failed to get drawing'}), 500

@drawings_bp.route('/<int:drawing_id>/file', methods=['GET'])
@jwt_required()
def download_drawing(drawing_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        drawing = Drawing.query.get(drawing_id)
        if not drawing:
            return jsonify({'error': 'Drawing not found'}), 404

        # Check permissions
        project = drawing.project
        if user.role not in ['admin', 'reviewer'] and \
           project.submitter_id != user.id and \
           project.assigned_reviewer_id != user.id:
            return jsonify({'error': 'Not authorized to download this drawing'}), 403

        directory = os.path.dirname(drawing.file_path)
        filename = os.path.basename(drawing.file_path)

        return send_from_directory(
            directory,
            filename,
            as_attachment=True,
            download_name=drawing.original_filename
        )

    except Exception as e:
        return jsonify({'error': 'Failed to download drawing'}), 500

@drawings_bp.route('/<int:drawing_id>', methods=['PUT'])
@jwt_required()
def update_drawing(drawing_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        drawing = Drawing.query.get(drawing_id)
        if not drawing:
            return jsonify({'error': 'Drawing not found'}), 404

        # Check permissions
        project = drawing.project
        if user.role not in ['admin', 'reviewer'] and \
           project.submitter_id != user.id:
            return jsonify({'error': 'Not authorized to update this drawing'}), 403

        data = request.get_json()

        # Update allowed fields
        allowed_fields = [
            'drawing_number', 'drawing_title', 'discipline',
            'scale', 'revision', 'sheet_number', 'status'
        ]

        for field in allowed_fields:
            if field in data:
                setattr(drawing, field, data[field])

        drawing.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'message': 'Drawing updated successfully',
            'drawing': drawing.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update drawing'}), 500

@drawings_bp.route('/<int:drawing_id>', methods=['DELETE'])
@jwt_required()
def delete_drawing(drawing_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        drawing = Drawing.query.get(drawing_id)
        if not drawing:
            return jsonify({'error': 'Drawing not found'}), 404

        # Check permissions (only admin or project submitter can delete)
        project = drawing.project
        if user.role != 'admin' and project.submitter_id != user.id:
            return jsonify({'error': 'Not authorized to delete this drawing'}), 403

        # Delete file from filesystem
        try:
            if os.path.exists(drawing.file_path):
                os.remove(drawing.file_path)
        except Exception as e:
            print(f"Error deleting file {drawing.file_path}: {str(e)}")

        # Delete database record
        db.session.delete(drawing)
        db.session.commit()

        return jsonify({'message': 'Drawing deleted successfully'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete drawing'}), 500

@drawings_bp.route('/project/<int:project_id>', methods=['GET'])
@jwt_required()
def get_project_drawings(project_id):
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

        # Get query parameters for filtering
        status = request.args.get('status')
        discipline = request.args.get('discipline')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        # Build query
        query = Drawing.query.filter_by(project_id=project_id)

        if status:
            query = query.filter(Drawing.status == status)
        if discipline:
            query = query.filter(Drawing.discipline == discipline)

        # Order by upload date (newest first)
        query = query.order_by(Drawing.uploaded_at.desc())

        # Paginate
        drawings_paginated = query.paginate(
            page=page, per_page=per_page, error_out=False
        )

        return jsonify({
            'drawings': [drawing.to_dict() for drawing in drawings_paginated.items],
            'total': drawings_paginated.total,
            'pages': drawings_paginated.pages,
            'current_page': page,
            'has_next': drawings_paginated.has_next,
            'has_prev': drawings_paginated.has_prev
        })

    except Exception as e:
        return jsonify({'error': 'Failed to get drawings'}), 500