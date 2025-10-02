#!/usr/bin/env python3
"""
Initialize sample California Building Code compliance rules
Run this script to populate the database with initial compliance rules
"""

from app import create_app, db
from app.models.compliance import ComplianceRule

def init_compliance_rules():
    """Initialize sample compliance rules for California Building Code"""

    # Sample compliance rules
    rules = [
        {
            'code_section': 'CBC 1613.1',
            'title': 'General Seismic Design Requirements',
            'description': 'All structures shall be designed to resist seismic forces in accordance with ASCE 7.',
            'category': 'seismic',
            'applies_to_project_types': ['commercial', 'institutional', 'residential'],
            'applies_to_disciplines': ['structural'],
            'severity_level': 'critical',
            'california_specific': True,
            'seismic_zone_4_required': True,
            'check_criteria': {
                'keywords': ['seismic', 'earthquake', 'lateral force', 'base shear'],
                'required_elements': ['seismic force analysis', 'lateral force resistance']
            }
        },
        {
            'code_section': 'CBC 1616',
            'title': 'Site Ground Motion Parameters',
            'description': 'Site-specific ground motion analysis required for Seismic Design Category D, E, F.',
            'category': 'seismic',
            'applies_to_project_types': ['commercial', 'institutional'],
            'applies_to_disciplines': ['structural'],
            'severity_level': 'critical',
            'california_specific': True,
            'seismic_zone_4_required': True,
            'check_criteria': {
                'keywords': ['site class', 'ground motion', 'response spectrum'],
                'required_elements': ['geotechnical report', 'site coefficients']
            }
        },
        {
            'code_section': 'CBC 1807.1',
            'title': 'Foundation Design Requirements',
            'description': 'Foundations shall be designed to resist all applied loads and provide adequate bearing capacity.',
            'category': 'structural',
            'applies_to_project_types': ['residential', 'commercial', 'industrial'],
            'applies_to_disciplines': ['structural'],
            'severity_level': 'critical',
            'california_specific': False,
            'check_criteria': {
                'keywords': ['foundation', 'footing', 'bearing capacity', 'settlement'],
                'required_elements': ['foundation plan', 'bearing pressure calculations']
            }
        },
        {
            'code_section': 'CBC 11B-206',
            'title': 'Accessible Routes',
            'description': 'Accessible routes shall connect all accessible elements and spaces within the site.',
            'category': 'accessibility',
            'applies_to_project_types': ['commercial', 'institutional', 'residential'],
            'applies_to_disciplines': ['architectural'],
            'severity_level': 'major',
            'california_specific': False,
            'check_criteria': {
                'keywords': ['accessible route', 'path of travel', 'ramp', 'door width'],
                'required_elements': ['accessibility plan', 'ramp details']
            }
        },
        {
            'code_section': 'CBC 11B-213',
            'title': 'Toilet and Bathing Facilities',
            'description': 'Accessible toilet and bathing facilities shall be provided in accordance with CBC requirements.',
            'category': 'accessibility',
            'applies_to_project_types': ['commercial', 'institutional'],
            'applies_to_disciplines': ['architectural'],
            'severity_level': 'major',
            'california_specific': False,
            'check_criteria': {
                'keywords': ['accessible toilet', 'grab bar', 'clear floor space'],
                'required_elements': ['restroom plans', 'fixture details']
            }
        },
        {
            'code_section': 'CBC 503.1',
            'title': 'Fire Districts',
            'description': 'Buildings located in fire districts shall comply with additional fire-resistive requirements.',
            'category': 'fire_safety',
            'applies_to_project_types': ['commercial', 'residential'],
            'applies_to_disciplines': ['architectural', 'structural'],
            'severity_level': 'major',
            'california_specific': True,
            'check_criteria': {
                'keywords': ['fire district', 'fire resistance', 'combustible construction'],
                'required_elements': ['fire district designation', 'construction type']
            }
        },
        {
            'code_section': 'CBC 705',
            'title': 'Fire Walls',
            'description': 'Fire walls shall have a fire-resistance rating and shall extend continuously from foundation to roof.',
            'category': 'fire_safety',
            'applies_to_project_types': ['commercial', 'industrial'],
            'applies_to_disciplines': ['architectural'],
            'severity_level': 'critical',
            'california_specific': False,
            'check_criteria': {
                'keywords': ['fire wall', 'fire rating', 'continuous'],
                'required_elements': ['fire wall details', 'rated assembly']
            }
        },
        {
            'code_section': 'CBC 1006.2',
            'title': 'Number of Exits',
            'description': 'Every space shall be provided with the number of exits required by occupant load.',
            'category': 'fire_safety',
            'applies_to_project_types': ['commercial', 'institutional'],
            'applies_to_disciplines': ['architectural'],
            'severity_level': 'critical',
            'california_specific': False,
            'check_criteria': {
                'keywords': ['exit', 'egress', 'occupant load', 'travel distance'],
                'required_elements': ['egress plan', 'occupancy calculations']
            }
        },
        {
            'code_section': 'Title 24 Part 6',
            'title': 'Building Energy Efficiency Standards',
            'description': 'Buildings shall comply with energy efficiency requirements for envelope, HVAC, and lighting.',
            'category': 'energy',
            'applies_to_project_types': ['residential', 'commercial'],
            'applies_to_disciplines': ['architectural', 'mechanical'],
            'severity_level': 'major',
            'california_specific': True,
            'title24_related': True,
            'check_criteria': {
                'keywords': ['insulation', 'u-factor', 'energy efficiency', 'hvac'],
                'required_elements': ['energy compliance forms', 'insulation schedule']
            }
        },
        {
            'code_section': 'Title 24 Part 11',
            'title': 'California Green Building Standards (CALGreen)',
            'description': 'Buildings shall meet mandatory green building measures for water and energy efficiency.',
            'category': 'energy',
            'applies_to_project_types': ['commercial', 'residential'],
            'applies_to_disciplines': ['architectural', 'mechanical', 'plumbing'],
            'severity_level': 'major',
            'california_specific': True,
            'title24_related': True,
            'check_criteria': {
                'keywords': ['calgreen', 'water efficiency', 'waste reduction'],
                'required_elements': ['green building checklist', 'water efficiency plan']
            }
        },
        {
            'code_section': 'CBC 2306.1',
            'title': 'Wood Construction Requirements',
            'description': 'Wood construction shall comply with appropriate design standards and connection requirements.',
            'category': 'structural',
            'applies_to_project_types': ['residential', 'commercial'],
            'applies_to_disciplines': ['structural'],
            'severity_level': 'major',
            'california_specific': False,
            'check_criteria': {
                'keywords': ['wood framing', 'connection', 'lumber grade', 'fastener'],
                'required_elements': ['framing plan', 'connection details']
            }
        },
        {
            'code_section': 'CBC 1810',
            'title': 'Deep Foundation Requirements',
            'description': 'Deep foundations including piles and caissons shall be designed for load capacity and settlement.',
            'category': 'structural',
            'applies_to_project_types': ['commercial', 'industrial'],
            'applies_to_disciplines': ['structural'],
            'severity_level': 'critical',
            'california_specific': False,
            'seismic_zone_4_required': True,
            'check_criteria': {
                'keywords': ['pile', 'caisson', 'deep foundation', 'load capacity'],
                'required_elements': ['foundation plan', 'pile load test']
            }
        }
    ]

    print("Initializing California Building Code compliance rules...")

    # Clear existing rules (optional - uncomment if you want to reset)
    # ComplianceRule.query.delete()

    created_count = 0
    updated_count = 0

    for rule_data in rules:
        # Check if rule already exists
        existing_rule = ComplianceRule.query.filter_by(
            code_section=rule_data['code_section']
        ).first()

        if existing_rule:
            # Update existing rule
            for key, value in rule_data.items():
                setattr(existing_rule, key, value)
            updated_count += 1
            print(f"Updated: {rule_data['code_section']} - {rule_data['title']}")
        else:
            # Create new rule
            rule = ComplianceRule(**rule_data)
            db.session.add(rule)
            created_count += 1
            print(f"Created: {rule_data['code_section']} - {rule_data['title']}")

    try:
        db.session.commit()
        print(f"\n✅ Successfully initialized compliance rules!")
        print(f"   Created: {created_count} new rules")
        print(f"   Updated: {updated_count} existing rules")
        print(f"   Total: {len(rules)} rules in database")

        # Print summary by category
        categories = {}
        for rule in ComplianceRule.query.all():
            cat = rule.category or 'general'
            categories[cat] = categories.get(cat, 0) + 1

        print(f"\nRules by category:")
        for category, count in sorted(categories.items()):
            print(f"   {category}: {count}")

    except Exception as e:
        db.session.rollback()
        print(f"❌ Error initializing compliance rules: {str(e)}")
        return False

    return True

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        success = init_compliance_rules()
        if not success:
            exit(1)
        else:
            print("\n🎉 Compliance rules initialization complete!")
            print("You can now use the automated compliance checking features.")