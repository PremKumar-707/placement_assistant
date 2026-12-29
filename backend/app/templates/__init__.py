from starlette.templating import Jinja2Templates

templates = Jinja2Templates(directory="app/templates")

# template_engine is compatible with the call pattern: template_engine.TemplateResponse("dashboard.html", dashboard_data)
# Note: The actual usage in dashboard.py passes request as part of dashboard_data context
template_engine = templates.TemplateResponse