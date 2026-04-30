DEFAULT_EXTENSIONS = [
    {
        "code": "ext.device_health_dashboard", "name": "设备健康看板", "icon": "📈",
        "description": "查看设备健康状态、实时趋势、波形归档和故障日志", "route": "#/extensions/device-health-dashboard",
        "target": "_self", "enabled": True, "required_permission": "ext.device_health_dashboard", "sort_order": 10,
    },
    {"code": "ext.knowledge_base", "name": "知识库管理", "icon": "📚", "description": "占位", "route": "#/extensions/knowledge-base", "target": "_self", "enabled": False, "required_permission": "ext.knowledge_base", "sort_order": 20},
    {"code": "ext.dify_workflows", "name": "Dify 工作流管理", "icon": "🧠", "description": "占位", "route": "#/extensions/dify-workflows", "target": "_self", "enabled": False, "required_permission": "ext.dify_workflows", "sort_order": 30},
    {"code": "ext.agents", "name": "智能体管理", "icon": "🤖", "description": "占位", "route": "#/extensions/agents", "target": "_self", "enabled": False, "required_permission": "ext.agents", "sort_order": 40},
]
