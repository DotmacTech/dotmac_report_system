from .agents import AgentListResource, AgentStatsResource, AgentConversationsResource, AgentLeaderboardResource
from .conversations import ConversationListResource, ConversationDetailResource, ActiveConversationsResource, ResolvedConversationsResource
from .analytics import AnalyticsOverviewResource, AnalyticsTrendsResource, TeamPerformanceResource
from .exports import ExportAgentsCSVResource, ExportConversationsCSVResource, ExportAnalyticsJSONResource
from .grafana import GrafanaMetricsResource

def register_resources(api):
    # Agent resources
    api.add_resource(AgentListResource, '/api/agents/')
    api.add_resource(AgentStatsResource, '/api/agents/<int:agent_id>/stats/')
    api.add_resource(AgentConversationsResource, '/api/agents/<int:agent_id>/conversations/')
    api.add_resource(AgentLeaderboardResource, '/api/agents/leaderboard/')
    
    # Conversation resources
    api.add_resource(ConversationListResource, '/api/conversations/')
    api.add_resource(ConversationDetailResource, '/api/conversations/<int:conversation_id>/')
    api.add_resource(ActiveConversationsResource, '/api/conversations/active/')
    api.add_resource(ResolvedConversationsResource, '/api/conversations/resolved/')
    
    # Analytics resources
    api.add_resource(AnalyticsOverviewResource, '/api/analytics/overview/')
    api.add_resource(AnalyticsTrendsResource, '/api/analytics/trends/')
    api.add_resource(TeamPerformanceResource, '/api/analytics/team-performance/')
    
    # Export resources
    api.add_resource(ExportAgentsCSVResource, '/api/export/agents/csv/')
    api.add_resource(ExportConversationsCSVResource, '/api/export/conversations/csv/')
    api.add_resource(ExportAnalyticsJSONResource, '/api/export/analytics/json/')
    
    # Grafana resources
    api.add_resource(GrafanaMetricsResource, '/api/grafana/')
