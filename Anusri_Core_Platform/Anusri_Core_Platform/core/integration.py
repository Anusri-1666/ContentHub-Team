
from modules.ai_transformer.engine import transform_content
from modules.report_generator.generator import generate_report
from modules.report_generator.exports import make_downloads
from modules.workflow_engine.workflow import run_workflow
def create_report(source_text, transformed_text, report_type="General"):
    return generate_report(source_text, transformed_text, report_type)
def build_downloads(content, title="Generated Content"):
    return make_downloads(content, title)
__all__ = ["transform_content","create_report","build_downloads","run_workflow"]
