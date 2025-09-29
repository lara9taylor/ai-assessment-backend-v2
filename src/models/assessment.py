from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Assessment(db.Model):
    __tablename__ = 'assessments'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), unique=True, nullable=False)
    business_name = db.Column(db.String(200), nullable=False)
    contact_name = db.Column(db.String(200), nullable=False)
    contact_email = db.Column(db.String(200), nullable=False)
    business_type = db.Column(db.String(100))
    status = db.Column(db.String(50), default='in_progress')
    responses_json = db.Column(db.Text)
    analysis_results_json = db.Column(db.Text)
    report_status = db.Column(db.String(50), default='not_started')
    report_progress = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    def get_responses(self):
        """Get responses as dictionary"""
        if self.responses_json:
            return json.loads(self.responses_json)
        return {}
    
    def set_responses(self, responses):
        """Set responses from dictionary"""
        self.responses_json = json.dumps(responses)
    
    def get_analysis_results(self):
        """Get analysis results as dictionary"""
        if self.analysis_results_json:
            return json.loads(self.analysis_results_json)
        return {}
    
    def set_analysis_results(self, results):
        """Set analysis results from dictionary"""
        self.analysis_results_json = json.dumps(results)
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'session_id': self.session_id,
            'business_name': self.business_name,
            'contact_name': self.contact_name,
            'contact_email': self.contact_email,
            'business_type': self.business_type,
            'status': self.status,
            'report_status': self.report_status,
            'report_progress': self.report_progress,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

