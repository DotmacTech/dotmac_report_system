from flask_restx import Resource
from flask import request
from datetime import datetime
from app.services.analytics_service import AnalyticsService

class AnalyticsOverviewResource(Resource):
    def get(self):
        """Get dashboard overview metrics"""
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date:
            start_date = datetime.fromisoformat(start_date)
        if end_date:
            end_date = datetime.fromisoformat(end_date)
        
        metrics = AnalyticsService.get_overview_metrics(start_date, end_date)
        return metrics

class AnalyticsTrendsResource(Resource):
    def get(self):
        """Get time-based trends"""
        days = request.args.get('days', 30, type=int)
        trends = AnalyticsService.get_trends_data(days)
        return {'trends': trends}

class TeamPerformanceResource(Resource):
    def get(self):
        """Get team-level statistics"""
        performance = AnalyticsService.get_team_performance()
        return {'teams': performance}