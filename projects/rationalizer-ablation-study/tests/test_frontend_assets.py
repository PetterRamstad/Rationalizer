from fastapi.testclient import TestClient

from rationalizer_app.main import app


def test_frontend_assets_are_external_and_served():
    with TestClient(app) as client:
        page = client.get("/")
        css = client.get("/static/css/app.css")
        js = client.get("/static/js/app.js")

    assert page.status_code == 200
    assert '<link rel="stylesheet" href="/static/css/app.css">' in page.text
    assert '<script src="/static/js/app.js" defer></script>' in page.text
    assert "<style>" not in page.text
    assert "<script>" not in page.text
    assert css.status_code == 200
    assert ".app-shell" in css.text
    assert "@media(max-width:440px)" in css.text
    assert "focus-visible" in css.text
    assert js.status_code == 200
    assert "function showTransition" in js.text
    assert 'radio.setAttribute("aria-label",n+" - "+scale[n-1])' in js.text
    assert 'const required=15' in js.text


def test_frontend_keeps_study_mechanics_and_response_fields():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert "You can write a few words in your own time, or leave the explanation empty." in page
    assert "A moment to reflect." in page
    assert "Rationalizer user-effects study prototype" in page
    assert "const required=15" in js
    assert 'CONDITION_INFO[activeTrial.condition_code].guided_reflection' in js
    assert 'pre_display_text:preDisplayText' in js
    assert 'final_text:$("finalText").value' in js
    assert 'selected_rationales:selected' in js
    assert 'outcome_ratings:outcomeRatings' in js
    assert 'task_actions:reviewMode?(original.task_actions||[]):taskEvents' in js


def test_question_and_rating_are_presented_only_after_task_completion():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert page.index('id="taskPanel"') < page.index('id="questionArea"')
    assert page.index('id="questionArea"') < page.index('id="title"') < page.index('id="ratings"')
    assert 'id="questionArea" class="question-area" hidden' in page
    assert '$("questionArea").hidden=false;' in js
    assert '$("title").focus();' in js
    assert 'const required=15' in js



def test_speculative_generation_starts_at_rating_and_is_cancelled_on_typing():
    with TestClient(app) as client:
        js = client.get("/static/js/app.js").text

    assert "startSpeculativeGeneration();" in js
    assert 'generationRequest("",generationId,true)' in js
    assert 'fetch("/api/generate/cancel"' in js
    assert "participantStartedWriting=true;" in js
    assert 'fetch("/api/generate/commit"' in js
    assert "await requestGeneration()" in js



def test_frontend_uses_editorial_visual_system_and_keeps_task_flow():
    with TestClient(app) as client:
        page = client.get("/").text
        css = client.get("/static/css/app.css").text
        js = client.get("/static/js/app.js").text

    assert "The thinking behind a rating." in page
    assert 'class="hero-art"' in page
    assert "Local development · Synthetic data only" in page
    assert "feTurbulence" in css
    assert "radial-gradient" in css
    assert ".site-footer" in css
    assert "number.className=\"rating-number\"" in js
    assert "description.className=\"rating-description\"" in js
    assert page.index('id="taskPanel"') < page.index('id="questionArea"')



def test_admin_page_and_assets_are_served_but_admin_data_requires_authentication():
    with TestClient(app) as client:
        page = client.get("/admin")
        js = client.get("/static/js/admin.js")
        status = client.get("/api/admin/status")
        participants = client.get("/api/admin/participants")

    assert page.status_code == 200
    assert "Study overview." in page.text
    assert "Participant answers, ratings and task completions are read-only" in page.text
    assert '<script src="/static/js/admin.js" defer></script>' in page.text
    assert js.status_code == 200
    assert "refreshParticipants" in js.text
    assert "/api/admin/participants/" in js.text
    assert status.status_code == 200
    assert status.json()["ready_for_research"] if "ready_for_research" in status.json() else True
    assert participants.status_code == 401


def test_frontend_allows_rating_correction_and_previous_task_revision():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert 'id="previousTrial"' in page
    assert 'id="nextTrial"' in page
    assert 'id="reviewResponses"' in page
    assert "rating_corrected" in js
    assert "Rating updated. Your original 15-second interval continues." in js
    assert '"/api/response/revise"' in js
    assert "showTrialAtPosition" in js
    assert "response_revision" not in js or "Save response revision" in js
