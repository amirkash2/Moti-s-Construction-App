import os
import re
from typing import Dict, List, Any
import ezdxf
import PyPDF2
from PIL import Image

from ..models.drawing import Drawing
from ..models.compliance import ComplianceRule, ComplianceCheck
from .. import db

class FileProcessor:
    """Handles processing of uploaded drawing files"""

    @staticmethod
    def process_drawing(drawing: Drawing) -> Dict[str, Any]:
        """
        Process an uploaded drawing file to extract metadata and run initial checks
        """
        try:
            results = {
                'metadata': {},
                'extracted_content': '',
                'compliance_flags': {},
                'layers': [],
                'errors': []
            }

            if drawing.file_type in ['dwg', 'dxf']:
                results.update(FileProcessor._process_cad_file(drawing))
            elif drawing.file_type == 'pdf':
                results.update(FileProcessor._process_pdf_file(drawing))

            # Update drawing with extracted information
            if results['extracted_content']:
                drawing.extracted_text = results['extracted_content']

            if results['layers']:
                drawing.cad_layers = results['layers']

            # Set compliance flags
            drawing.requires_structural_review = results['compliance_flags'].get('structural', False)
            drawing.requires_seismic_analysis = results['compliance_flags'].get('seismic', False)

            # Auto-detect drawing metadata if not provided
            if not drawing.drawing_number and results['metadata'].get('drawing_number'):
                drawing.drawing_number = results['metadata']['drawing_number']

            if not drawing.drawing_title and results['metadata'].get('title'):
                drawing.drawing_title = results['metadata']['title']

            if not drawing.discipline and results['metadata'].get('discipline'):
                drawing.discipline = results['metadata']['discipline']

            db.session.commit()

            # Run initial compliance checks
            FileProcessor._run_initial_compliance_checks(drawing)

            return results

        except Exception as e:
            results['errors'].append(f"Processing error: {str(e)}")
            return results

    @staticmethod
    def _process_cad_file(drawing: Drawing) -> Dict[str, Any]:
        """Process DWG/DXF files using ezdxf"""
        results = {
            'metadata': {},
            'extracted_content': '',
            'compliance_flags': {},
            'layers': [],
            'errors': []
        }

        try:
            # Read the DXF/DWG file
            doc = ezdxf.readfile(drawing.file_path)

            # Extract layer information
            layers = []
            for layer in doc.layers:
                layers.append({
                    'name': layer.dxf.name,
                    'color': layer.dxf.color,
                    'linetype': layer.dxf.linetype,
                    'lineweight': getattr(layer.dxf, 'lineweight', None)
                })
            results['layers'] = layers

            # Extract text entities for content search
            text_content = []
            msp = doc.modelspace()

            for entity in msp.query('TEXT MTEXT'):
                if hasattr(entity.dxf, 'text'):
                    text_content.append(entity.dxf.text)
                elif hasattr(entity, 'text'):
                    text_content.append(entity.text)

            results['extracted_content'] = ' '.join(text_content)

            # Auto-detect drawing information from text
            content_lower = results['extracted_content'].lower()

            # Try to find drawing number patterns
            drawing_patterns = [
                r'(?:drawing|dwg|sheet)\s*(?:no|#|num)?\s*:?\s*([a-zA-Z0-9\-_.]+)',
                r'([a-zA-Z]\d+(?:\.\d+)?)',  # Common patterns like A1, S2.1, etc.
            ]

            for pattern in drawing_patterns:
                match = re.search(pattern, results['extracted_content'], re.IGNORECASE)
                if match:
                    results['metadata']['drawing_number'] = match.group(1)
                    break

            # Detect discipline from layers or text
            discipline_keywords = {
                'architectural': ['arch', 'wall', 'door', 'window', 'room'],
                'structural': ['beam', 'column', 'foundation', 'rebar', 'concrete'],
                'mechanical': ['hvac', 'duct', 'unit', 'supply', 'return'],
                'electrical': ['power', 'light', 'panel', 'circuit', 'outlet'],
                'plumbing': ['water', 'sewer', 'drain', 'fixture', 'pipe'],
                'civil': ['site', 'grade', 'utility', 'storm', 'paving']
            }

            layer_text = ' '.join([layer['name'] for layer in layers]).lower()
            combined_text = (content_lower + ' ' + layer_text).lower()

            for discipline, keywords in discipline_keywords.items():
                if any(keyword in combined_text for keyword in keywords):
                    results['metadata']['discipline'] = discipline
                    break

            # Set compliance flags based on content
            structural_keywords = ['beam', 'column', 'foundation', 'seismic', 'structural']
            if any(keyword in content_lower for keyword in structural_keywords):
                results['compliance_flags']['structural'] = True

            seismic_keywords = ['seismic', 'earthquake', 'lateral', 'shear wall', 'base isolation']
            if any(keyword in content_lower for keyword in seismic_keywords):
                results['compliance_flags']['seismic'] = True

        except ezdxf.DXFStructureError as e:
            results['errors'].append(f"DXF structure error: {str(e)}")
        except Exception as e:
            results['errors'].append(f"CAD processing error: {str(e)}")

        return results

    @staticmethod
    def _process_pdf_file(drawing: Drawing) -> Dict[str, Any]:
        """Process PDF files using PyPDF2"""
        results = {
            'metadata': {},
            'extracted_content': '',
            'compliance_flags': {},
            'layers': [],
            'errors': []
        }

        try:
            with open(drawing.file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                # Extract metadata
                if pdf_reader.metadata:
                    results['metadata'] = {
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'subject': pdf_reader.metadata.get('/Subject', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'producer': pdf_reader.metadata.get('/Producer', ''),
                        'creation_date': pdf_reader.metadata.get('/CreationDate', ''),
                        'modification_date': pdf_reader.metadata.get('/ModDate', ''),
                        'pages': len(pdf_reader.pages)
                    }

                # Extract text from all pages
                text_content = []
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        if text.strip():
                            text_content.append(text)
                    except Exception as e:
                        results['errors'].append(f"Error extracting text from page {page_num + 1}: {str(e)}")

                results['extracted_content'] = '\n'.join(text_content)

                # Auto-detect information from extracted text
                content_lower = results['extracted_content'].lower()

                # Try to find drawing number
                drawing_patterns = [
                    r'(?:drawing|dwg|sheet)\s*(?:no|#|num)?\s*:?\s*([a-zA-Z0-9\-_.]+)',
                    r'([a-zA-Z]\d+(?:\.\d+)?)',
                ]

                for pattern in drawing_patterns:
                    match = re.search(pattern, results['extracted_content'], re.IGNORECASE)
                    if match:
                        results['metadata']['drawing_number'] = match.group(1)
                        break

                # Use PDF title if available and no drawing number found
                if not results['metadata'].get('drawing_number') and results['metadata'].get('title'):
                    results['metadata']['drawing_number'] = results['metadata']['title']

                # Detect discipline
                discipline_keywords = {
                    'architectural': ['architectural', 'floor plan', 'elevation', 'section'],
                    'structural': ['structural', 'foundation', 'framing', 'beam schedule'],
                    'mechanical': ['mechanical', 'hvac', 'ventilation', 'duct'],
                    'electrical': ['electrical', 'lighting', 'power', 'panel schedule'],
                    'plumbing': ['plumbing', 'water', 'sewer', 'fixture schedule'],
                    'civil': ['civil', 'site plan', 'grading', 'utility']
                }

                for discipline, keywords in discipline_keywords.items():
                    if any(keyword in content_lower for keyword in keywords):
                        results['metadata']['discipline'] = discipline
                        break

                # Set compliance flags
                structural_keywords = ['structural', 'foundation', 'seismic', 'beam', 'column']
                if any(keyword in content_lower for keyword in structural_keywords):
                    results['compliance_flags']['structural'] = True

                seismic_keywords = ['seismic', 'earthquake', 'lateral force', 'shear wall']
                if any(keyword in content_lower for keyword in seismic_keywords):
                    results['compliance_flags']['seismic'] = True

        except Exception as e:
            results['errors'].append(f"PDF processing error: {str(e)}")

        return results

    @staticmethod
    def _run_initial_compliance_checks(drawing: Drawing):
        """Run initial automated compliance checks on a drawing"""
        try:
            from .compliance_checker import ComplianceChecker
            checker = ComplianceChecker()
            checker.check_drawing(drawing)
        except Exception as e:
            print(f"Error running initial compliance checks: {str(e)}")

    @staticmethod
    def get_supported_formats() -> List[str]:
        """Return list of supported file formats"""
        return ['dwg', 'dxf', 'pdf']

    @staticmethod
    def validate_file(file_path: str, file_type: str) -> Dict[str, Any]:
        """Validate an uploaded file"""
        validation_result = {
            'valid': False,
            'errors': [],
            'warnings': [],
            'file_info': {}
        }

        try:
            if not os.path.exists(file_path):
                validation_result['errors'].append('File does not exist')
                return validation_result

            file_size = os.path.getsize(file_path)
            validation_result['file_info']['size'] = file_size

            # Check file size (max 100MB)
            max_size = 100 * 1024 * 1024  # 100MB
            if file_size > max_size:
                validation_result['errors'].append(f'File size ({file_size/1024/1024:.1f}MB) exceeds maximum allowed size (100MB)')
                return validation_result

            # Validate based on file type
            if file_type in ['dwg', 'dxf']:
                try:
                    doc = ezdxf.readfile(file_path)
                    validation_result['file_info']['layers'] = len(doc.layers)
                    validation_result['valid'] = True
                except Exception as e:
                    validation_result['errors'].append(f'Invalid CAD file: {str(e)}')

            elif file_type == 'pdf':
                try:
                    with open(file_path, 'rb') as file:
                        pdf_reader = PyPDF2.PdfReader(file)
                        validation_result['file_info']['pages'] = len(pdf_reader.pages)
                        validation_result['valid'] = True
                except Exception as e:
                    validation_result['errors'].append(f'Invalid PDF file: {str(e)}')

            else:
                validation_result['errors'].append(f'Unsupported file type: {file_type}')

        except Exception as e:
            validation_result['errors'].append(f'Validation error: {str(e)}')

        return validation_result