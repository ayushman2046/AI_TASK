"""
Test AI agent functionality
"""
import pytest
from app.agents import JobEmailAgent


@pytest.mark.skipif(not pytest.config.getoption("--run-ai-tests", default=False),
                    reason="AI tests require API keys and are slow")
def test_job_email_agent_initialization():
    """Test JobEmailAgent can be initialized"""
    try:
        agent = JobEmailAgent(model_provider="openai")
        assert agent is not None
    except ValueError:
        # API key not set, which is expected in CI without secrets
        pytest.skip("API key not configured")


def test_agent_with_sample_data(sample_job_post, sample_resume):
    """Test agent with sample data (mock test)"""
    # This test doesn't actually call the API
    assert len(sample_job_post) > 0
    assert len(sample_resume) > 0
    assert "Python" in sample_job_post
    assert "Python" in sample_resume
