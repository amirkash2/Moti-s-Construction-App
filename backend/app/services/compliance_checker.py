import re
from typing import List, Dict, Any
from datetime import datetime

from ..models.drawing import Drawing
from ..models.compliance import ComplianceRule, ComplianceCheck
from .. import db

class ComplianceChecker:
    """Automated compliance checking for California Building Code requirements"""

    def __init__(self):
        self.california_rules = self._load_california_rules()

    def check_drawing(self, drawing: Drawing) -> List[Dict[str, Any]]:
        """Run all applicable compliance checks on a drawing"""
        results = []

        # Get applicable rules based on drawing properties
        applicable_rules = self._get_applicable_rules(drawing)

        for rule in applicable_rules:
            try:
                result = self._check_rule(drawing, rule)
                if result:
                    results.append(result)
            except Exception as e:
                print(f"Error checking rule {rule.code_section}: {str(e)}")

        return results

    def _get_applicable_rules(self, drawing: Drawing) -> List[ComplianceRule]:
        """Get rules that apply to this specific drawing"""
        query = ComplianceRule.query.filter_by(is_active=True)

        # Filter by project type if specified
        if drawing.project.project_type:
            query = query.filter(
                db.or_(
                    ComplianceRule.applies_to_project_types.is_(None),
                    ComplianceRule.applies_to_project_types.contains([drawing.project.project_type])
                )
            )

        # Filter by discipline if specified
        if drawing.discipline:
            query = query.filter(
                db.or_(
                    ComplianceRule.applies_to_disciplines.is_(None),
                    ComplianceRule.applies_to_disciplines.contains([drawing.discipline])
                )
            )

        return query.all()

    def _check_rule(self, drawing: Drawing, rule: ComplianceRule) -> Dict[str, Any]:
        """Check a specific rule against a drawing"""
        check_result = {
            'rule_id': rule.id,
            'code_section': rule.code_section,
            'title': rule.title,
            'status': 'needs_review',  # Default status
            'confidence_score': 0.0,
            'findings': '',
            'recommendations': '',
            'auto_generated': True
        }

        # Get drawing content for analysis
        content = drawing.extracted_text or ''
        layers = drawing.cad_layers or []

        # Apply rule-specific logic
        if rule.code_section.startswith('CBC 1613'):  # Seismic requirements
            check_result.update(self._check_seismic_requirements(drawing, rule, content))
        elif rule.code_section.startswith('CBC 1807'):  # Foundation requirements
            check_result.update(self._check_foundation_requirements(drawing, rule, content))
        elif rule.code_section.startswith('CBC 11B'):  # Accessibility requirements
            check_result.update(self._check_accessibility_requirements(drawing, rule, content))
        elif 'Title 24' in rule.code_section:  # Energy requirements
            check_result.update(self._check_energy_requirements(drawing, rule, content))
        else:
            # Generic text-based checking
            check_result.update(self._check_generic_requirements(drawing, rule, content))

        # Save check result to database
        self._save_check_result(drawing.id, rule.id, check_result)

        return check_result

    def _check_seismic_requirements(self, drawing: Drawing, rule: ComplianceRule, content: str) -> Dict[str, Any]:
        """Check California seismic requirements (Zone 4)"""
        result = {
            'status': 'needs_review',
            'confidence_score': 0.6,
            'findings': '',
            'recommendations': ''
        }

        content_lower = content.lower()

        # Look for seismic-related keywords
        seismic_keywords = [
            'seismic', 'earthquake', 'lateral force', 'shear wall', 'diaphragm',
            'anchorage', 'drift', 'ductility', 'base shear', 'response spectrum'
        ]

        found_keywords = [kw for kw in seismic_keywords if kw in content_lower]

        if drawing.discipline == 'structural':
            if found_keywords:
                result['status'] = 'pass'
                result['confidence_score'] = 0.8
                result['findings'] = f"Seismic design elements found: {', '.join(found_keywords)}"
                result['recommendations'] = "Verify seismic calculations comply with ASCE 7-16 and CBC 1613."
            else:
                result['status'] = 'warning'
                result['confidence_score'] = 0.7
                result['findings'] = "No explicit seismic design references found in structural drawing."
                result['recommendations'] = "Ensure seismic design requirements per CBC 1613 are addressed."

        elif drawing.discipline == 'architectural':
            # Check for seismic separation details
            separation_keywords = ['seismic joint', 'expansion joint', 'separation']
            found_separation = [kw for kw in separation_keywords if kw in content_lower]

            if found_separation:
                result['status'] = 'pass'
                result['confidence_score'] = 0.7
                result['findings'] = f"Seismic separation details found: {', '.join(found_separation)}"
            else:
                result['status'] = 'warning'
                result['findings'] = "Consider seismic separation requirements for architectural elements."

        return result

    def _check_foundation_requirements(self, drawing: Drawing, rule: ComplianceRule, content: str) -> Dict[str, Any]:
        """Check foundation design requirements"""
        result = {
            'status': 'needs_review',
            'confidence_score': 0.5,
            'findings': '',
            'recommendations': ''
        }

        content_lower = content.lower()

        foundation_keywords = [
            'foundation', 'footing', 'pile', 'caisson', 'grade beam',
            'soil bearing', 'reinforcement', 'concrete strength'
        ]

        found_keywords = [kw for kw in foundation_keywords if kw in content_lower]

        if drawing.discipline == 'structural' and 'foundation' in drawing.drawing_title.lower():
            if found_keywords:
                result['status'] = 'pass'
                result['confidence_score'] = 0.8
                result['findings'] = f"Foundation design elements found: {', '.join(found_keywords)}"
                result['recommendations'] = "Verify foundation design complies with CBC 1807 and geotechnical report."
            else:
                result['status'] = 'fail'
                result['confidence_score'] = 0.9
                result['findings'] = "Foundation drawing missing key design elements."
                result['recommendations'] = "Include foundation sizing, reinforcement, and soil bearing capacity."

        return result

    def _check_accessibility_requirements(self, drawing: Drawing, rule: ComplianceRule, content: str) -> Dict[str, Any]:
        """Check ADA/California accessibility requirements"""
        result = {
            'status': 'needs_review',
            'confidence_score': 0.4,
            'findings': '',
            'recommendations': ''
        }

        content_lower = content.lower()

        accessibility_keywords = [
            'accessible', 'ada', 'handicap', 'disabled', 'ramp', 'grab bar',
            'door width', 'corridor width', 'toilet', 'parking'
        ]

        found_keywords = [kw for kw in accessibility_keywords if kw in content_lower]

        if drawing.discipline == 'architectural':
            if 'plan' in drawing.drawing_title.lower():
                if found_keywords:
                    result['status'] = 'pass'
                    result['confidence_score'] = 0.7
                    result['findings'] = f"Accessibility features found: {', '.join(found_keywords)}"
                    result['recommendations'] = "Verify compliance with CBC Chapter 11B and ADA requirements."
                else:
                    result['status'] = 'warning'
                    result['confidence_score'] = 0.8
                    result['findings'] = "No explicit accessibility features identified."
                    result['recommendations'] = "Ensure compliance with CBC 11B accessibility requirements."

        return result

    def _check_energy_requirements(self, drawing: Drawing, rule: ComplianceRule, content: str) -> Dict[str, Any]:
        """Check Title 24 energy efficiency requirements"""
        result = {
            'status': 'needs_review',
            'confidence_score': 0.3,
            'findings': '',
            'recommendations': ''
        }

        content_lower = content.lower()

        energy_keywords = [
            'insulation', 'r-value', 'u-factor', 'window performance', 'hvac',
            'energy efficient', 'thermal', 'lighting', 'controls'
        ]

        found_keywords = [kw for kw in energy_keywords if kw in content_lower]

        if drawing.discipline in ['architectural', 'mechanical']:
            if found_keywords:
                result['status'] = 'pass'
                result['confidence_score'] = 0.6
                result['findings'] = f"Energy efficiency elements found: {', '.join(found_keywords)}"
                result['recommendations'] = "Verify compliance with Title 24 Part 6 energy standards."

        return result

    def _check_generic_requirements(self, drawing: Drawing, rule: ComplianceRule, content: str) -> Dict[str, Any]:
        """Generic rule checking based on keywords"""
        result = {
            'status': 'needs_review',
            'confidence_score': 0.2,
            'findings': f"Manual review required for {rule.code_section}",
            'recommendations': f"Review drawing for compliance with {rule.title}"
        }

        # Simple keyword matching if check criteria is available
        if rule.check_criteria and 'keywords' in rule.check_criteria:
            content_lower = content.lower()
            required_keywords = rule.check_criteria['keywords']
            found_keywords = [kw for kw in required_keywords if kw in content_lower]

            if found_keywords:
                result['status'] = 'pass'
                result['confidence_score'] = 0.5
                result['findings'] = f"Found relevant keywords: {', '.join(found_keywords)}"

        return result

    def _save_check_result(self, drawing_id: int, rule_id: int, result: Dict[str, Any]):
        """Save compliance check result to database"""
        try:
            # Check if result already exists
            existing_check = ComplianceCheck.query.filter_by(
                drawing_id=drawing_id,
                rule_id=rule_id
            ).first()

            if existing_check:
                # Update existing check
                existing_check.status = result['status']
                existing_check.confidence_score = result['confidence_score']
                existing_check.findings = result['findings']
                existing_check.recommendations = result['recommendations']
                existing_check.checked_at = datetime.utcnow()
            else:
                # Create new check
                check = ComplianceCheck(
                    drawing_id=drawing_id,
                    rule_id=rule_id,
                    status=result['status'],
                    confidence_score=result['confidence_score'],
                    findings=result['findings'],
                    recommendations=result['recommendations'],
                    auto_generated=result['auto_generated']
                )
                db.session.add(check)

            db.session.commit()

        except Exception as e:
            db.session.rollback()
            print(f"Error saving compliance check result: {str(e)}")

    def _load_california_rules(self) -> List[Dict[str, Any]]:
        """Load California-specific building code rules"""
        # This would typically be loaded from a database or configuration file
        # For now, return a basic set of rules
        return [
            {
                'code_section': 'CBC 1613.1',
                'title': 'General Seismic Requirements',
                'keywords': ['seismic', 'earthquake', 'lateral', 'shear wall'],
                'discipline': 'structural'
            },
            {
                'code_section': 'CBC 1807',
                'title': 'Foundation Design',
                'keywords': ['foundation', 'footing', 'soil bearing'],
                'discipline': 'structural'
            },
            {
                'code_section': 'CBC 11B-206',
                'title': 'Accessible Routes',
                'keywords': ['accessible', 'ada', 'ramp', 'door width'],
                'discipline': 'architectural'
            }
        ]

    def get_compliance_summary(self, drawing: Drawing) -> Dict[str, Any]:
        """Get a summary of compliance check results for a drawing"""
        checks = ComplianceCheck.query.filter_by(drawing_id=drawing.id).all()

        summary = {
            'total_checks': len(checks),
            'passed': 0,
            'failed': 0,
            'warnings': 0,
            'needs_review': 0,
            'critical_issues': 0,
            'major_issues': 0,
            'minor_issues': 0
        }

        for check in checks:
            final_status = check.final_status

            if final_status == 'pass':
                summary['passed'] += 1
            elif final_status == 'fail':
                summary['failed'] += 1
            elif final_status == 'warning':
                summary['warnings'] += 1
            else:
                summary['needs_review'] += 1

            # Count by severity
            if check.rule.severity_level == 'critical':
                summary['critical_issues'] += 1
            elif check.rule.severity_level == 'major':
                summary['major_issues'] += 1
            else:
                summary['minor_issues'] += 1

        return summary