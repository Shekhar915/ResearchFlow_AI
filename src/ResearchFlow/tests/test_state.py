

def test_research_state_declares_every_pipeline_field():
    from ResearchFlow.state.research_state import Research_state

    expected = {'question', 'research_required', 'research_notes', 'analysis', 'final_answer',
                'analysis_complete', 'missing_sections', 'analysis_attempts', 'approved'}
    assert expected <= set(Research_state.__annotations__)
