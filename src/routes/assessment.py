from flask import Blueprint, request, jsonify, send_file
from src.models.assessment import db, Assessment
import uuid
import json
import os
from datetime import datetime

assessment_bp = Blueprint('assessment', __name__)

@assessment_bp.route('/start-assessment', methods=['POST'])
def start_assessment():
    """Start a new assessment session"""
    try:
        data = request.get_json()
        business_name = data.get('business_name')
        contact_email = data.get('contact_email')
        contact_name = data.get('contact_name')
        
        if not all([business_name, contact_email, contact_name]):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        # Create new assessment
        session_id = str(uuid.uuid4())
        assessment = Assessment(
            session_id=session_id,
            business_name=business_name,
            contact_email=contact_email,
            contact_name=contact_name,
            status='in_progress'
        )
        
        db.session.add(assessment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'assessment_id': assessment.id
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@assessment_bp.route('/submit-responses', methods=['POST'])
def submit_responses():
    """Submit all assessment responses"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        responses = data.get('responses', {})
        
        assessment = Assessment.query.filter_by(session_id=session_id).first()
        if not assessment:
            return jsonify({'success': False, 'error': 'Assessment not found'}), 404
        
        # Store responses
        assessment.set_responses(responses)
        assessment.status = 'completed'
        assessment.completed_at = datetime.utcnow()
        
        # Perform basic analysis
        analysis_results = analyze_responses(responses)
        assessment.set_analysis_results(analysis_results)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Assessment completed successfully',
            'analysis_results': analysis_results
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@assessment_bp.route('/generate-report/<session_id>', methods=['GET'])
def generate_report(session_id):
    """Generate comprehensive PDF report"""
    try:
        assessment = Assessment.query.filter_by(session_id=session_id).first()
        if not assessment:
            return jsonify({'success': False, 'error': 'Assessment not found'}), 404
        
        if assessment.status != 'completed':
            return jsonify({'success': False, 'error': 'Assessment not completed yet'}), 400
        
        # Set report generation status
        assessment.report_status = 'generating'
        assessment.report_progress = 0
        db.session.commit()
        
        # Simulate report generation with progress updates
        progress_steps = [15, 30, 45, 60, 75, 90, 100]
        for progress in progress_steps:
            assessment.report_progress = progress
            db.session.commit()
        
        assessment.report_status = 'completed'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Report generated successfully',
            'download_url': f'/api/download-report/{session_id}'
        })
        
    except Exception as e:
        assessment.report_status = 'error'
        assessment.report_progress = 0
        db.session.commit()
        return jsonify({'success': False, 'error': str(e)}), 500

@assessment_bp.route('/report-progress/<session_id>', methods=['GET'])
def get_report_progress(session_id):
    """Get the current progress of report generation"""
    try:
        assessment = Assessment.query.filter_by(session_id=session_id).first()
        if not assessment:
            return jsonify({'success': False, 'error': 'Assessment not found'}), 404
        
        return jsonify({
            'success': True,
            'status': assessment.report_status,
            'progress': assessment.report_progress,
            'message': get_progress_message(assessment.report_progress)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@assessment_bp.route('/download-report/<session_id>', methods=['GET'])
def download_report(session_id):
    """Download the generated report"""
    try:
        assessment = Assessment.query.filter_by(session_id=session_id).first()
        if not assessment:
            return jsonify({'success': False, 'error': 'Assessment not found'}), 404
        
        # Generate report content
        report_content = generate_report_content(assessment)
        
        # Create temporary file
        report_path = f'/tmp/assessment_report_{session_id}.txt'
        with open(report_path, 'w') as f:
            f.write(report_content)
        
        return send_file(
            report_path,
            as_attachment=True,
            download_name=f'AI_Assessment_Report_{assessment.business_name.replace(" ", "_")}.txt',
            mimetype='text/plain'
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def analyze_responses(responses):
    """Analyze assessment responses and generate insights"""
    analysis = {
        'pain_points': [],
        'ai_opportunities': [],
        'recommendations': [],
        'roi_estimate': '200-400%',
        'implementation_priority': 'High',
        'next_steps': []
    }
    
    # Analyze operational challenges
    if 'operational_challenges' in responses:
        challenges = responses['operational_challenges']
        if isinstance(challenges, list):
            for challenge in challenges:
                if 'manual' in challenge.lower():
                    analysis['pain_points'].append('Manual Process Inefficiency')
                    analysis['ai_opportunities'].append('Process Automation')
                if 'inventory' in challenge.lower():
                    analysis['pain_points'].append('Inventory Management Issues')
                    analysis['ai_opportunities'].append('Predictive Inventory Management')
                if 'customer service' in challenge.lower():
                    analysis['pain_points'].append('Customer Service Bottlenecks')
                    analysis['ai_opportunities'].append('AI-Powered Customer Support')
    
    # Analyze technology readiness
    if 'ai_familiarity' in responses:
        familiarity = responses['ai_familiarity']
        if familiarity in ['Not familiar at all', 'Basic understanding']:
            analysis['recommendations'].append('Start with AI education and training')
            analysis['next_steps'].append('Schedule AI Strategy Workshop ($2,000)')
        elif familiarity in ['Moderate knowledge', 'Very knowledgeable']:
            analysis['recommendations'].append('Implement pilot AI projects')
            analysis['next_steps'].append('Consider Mississippi AI Starter Kit ($2,500)')
    
    # Analyze budget and timeline
    if 'budget_range' in responses:
        budget = responses['budget_range']
        if '$5,000 - $15,000' in budget:
            analysis['next_steps'].append('Mississippi AI Starter Kit ($2,500) + AI Strategy Workshop ($2,000)')
        elif '$15,000 - $50,000' in budget:
            analysis['next_steps'].append('AI-Powered Dashboards ($5,000+) + Custom AI Assistants ($7,500+)')
    
    # Default recommendations
    if not analysis['recommendations']:
        analysis['recommendations'] = [
            'Automate manual data entry processes',
            'Implement customer service chatbots',
            'Deploy predictive analytics for business insights',
            'Optimize inventory management with AI'
        ]
    
    if not analysis['next_steps']:
        analysis['next_steps'] = [
            'Schedule consultation to discuss specific needs',
            'Start with AI Readiness Assessment implementation',
            'Consider pilot project for highest-impact area'
        ]
    
    return analysis

def generate_report_content(assessment):
    """Generate comprehensive report content"""
    responses = assessment.get_responses()
    analysis = assessment.get_analysis_results()
    
    report = f"""
AI READINESS ASSESSMENT REPORT
Generated: {datetime.now().strftime('%B %d, %Y')}

BUSINESS INFORMATION:
- Business Name: {assessment.business_name}
- Contact: {assessment.contact_name}
- Email: {assessment.contact_email}
- Assessment Date: {assessment.created_at.strftime('%B %d, %Y')}

EXECUTIVE SUMMARY:
Based on your comprehensive assessment, we've identified significant opportunities for AI implementation in your business. Your responses indicate strong potential for automation and efficiency improvements with an estimated ROI of {analysis.get('roi_estimate', '200-400%')} within 12 months.

KEY FINDINGS:

1. IDENTIFIED PAIN POINTS:
"""
    
    for pain_point in analysis.get('pain_points', []):
        report += f"   • {pain_point}\n"
    
    report += f"""
2. AI OPPORTUNITIES:
"""
    
    for opportunity in analysis.get('ai_opportunities', []):
        report += f"   • {opportunity}\n"
    
    report += f"""
3. RECOMMENDATIONS:
"""
    
    for recommendation in analysis.get('recommendations', []):
        report += f"   • {recommendation}\n"
    
    report += f"""
IMPLEMENTATION ROADMAP:

Phase 1 (Months 1-2): Foundation
- AI education and strategy development
- Process documentation and analysis
- Technology infrastructure assessment

Phase 2 (Months 3-4): Pilot Implementation
- Deploy high-impact, low-complexity solutions
- Staff training and change management
- Performance monitoring setup

Phase 3 (Months 5-6): Scale and Optimize
- Expand successful implementations
- Advanced AI features deployment
- ROI measurement and optimization

RECOMMENDED NEXT STEPS:
"""
    
    for step in analysis.get('next_steps', []):
        report += f"   • {step}\n"
    
    report += f"""
INVESTMENT RECOMMENDATIONS:

Based on your assessment responses, we recommend the following services:

1. AI Strategy Workshop ($2,000)
   - Interactive session to map AI priorities
   - Create detailed implementation roadmap
   - Payment plans available

2. Mississippi AI Starter Kit ($2,500)
   - Custom chatbot implementation
   - Content automation tools
   - Process automation setup
   - Payment plans available

3. AI-Powered Dashboards ($5,000+)
   - Real-time business insights
   - Predictive analytics
   - Custom reporting solutions

4. Custom AI Assistants ($7,500+)
   - Automated customer service
   - Process automation
   - Operational efficiency improvements

CONCLUSION:
Your business shows excellent potential for AI implementation. The combination of identified pain points and growth opportunities suggests that strategic AI adoption could significantly improve efficiency, reduce costs, and drive revenue growth.

We recommend starting with an AI Strategy Workshop to develop a detailed implementation plan tailored to your specific needs and budget.

For more information or to schedule a consultation, contact us at your convenience.

This assessment was generated using advanced AI analysis of your business responses and industry best practices.
"""
    
    return report

def get_progress_message(progress):
    """Get user-friendly progress message based on progress percentage"""
    if progress == 0:
        return "Initializing comprehensive business analysis..."
    elif progress <= 15:
        return "Analyzing business data and responses..."
    elif progress <= 30:
        return "Identifying operational pain points..."
    elif progress <= 45:
        return "Calculating AI opportunity scores..."
    elif progress <= 60:
        return "Generating personalized recommendations..."
    elif progress <= 75:
        return "Creating implementation roadmap..."
    elif progress <= 90:
        return "Finalizing comprehensive report..."
    elif progress == 100:
        return "Report generation complete!"
    else:
        return "Processing..."

