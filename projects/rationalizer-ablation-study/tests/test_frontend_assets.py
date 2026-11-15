import re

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
    assert "let remaining=15" in js.text


def test_frontend_keeps_study_mechanics_and_response_fields():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert "An explanation is optional." in page
    assert "A moment to reflect." in page
    assert "Rationalizer · Research study" in page
    assert "Development prototype only" not in page
    assert "SYNTHETIC-001" not in page
    assert "Local development · Synthetic data only" not in page
    assert re.search(r"let\s+remaining\s*=\s*15\s*;", js)
    assert len(re.findall(r"required_seconds\s*:\s*15\b", js)) >= 2
    assert "reflectionWaitMs=15000" in js
    assert "CONDITION_INFO[activeTrial.condition_code]?.guided_reflection" in js
    assert "pre_display_text:preDisplayText" in js
    assert 'final_text:$("finalText").value' in js
    assert "selected_rationales:selected" in js
    assert "outcome_ratings:outcomeRatings" in js
    assert "task_actions:reviewMode?(original.task_actions||[]):taskEvents" in js


def test_question_and_rating_are_presented_only_after_task_completion():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert page.index('id="taskPanel"') < page.index('id="questionArea"')
    assert (
        page.index('id="questionArea"')
        < page.index('id="title"')
        < page.index('id="ratings"')
    )
    assert 'id="questionArea" class="question-area" hidden' in page
    assert '$("questionArea").hidden=false;' in js
    assert '$("title").focus();' in js
    assert "let remaining=15" in js


def test_rating_waits_15_seconds_then_generates_from_captured_rating_and_text():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert 'id="generationPanel"' in page
    assert 'id="suggestionPanel"' in page
    assert 'id="generationRetry"' in page
    assert "guidedReflectionActive=Boolean(CONDITION_INFO[activeTrial.condition_code]?.guided_reflection)" in js
    assert "void runGeneration();" in js
    assert 'modelInputText=$("own").value;' in js
    assert "self_input:selfInput,generation_id:requestId,speculative:false" in js
    assert "startSpeculativeGeneration" not in js
    assert "cancelSpeculativeGeneration" not in js
    assert 'fetch("/api/generate/cancel"' not in js
    assert 'fetch("/api/generate/commit"' not in js
    assert 'await logEvent("model_input_snapshot"' in js
    assert 'setParticipantPhase("loading")' in js
    assert 'setParticipantPhase("suggestions")' in js
    assert 'setParticipantPhase("reflection")' in js
    assert 'pre_display_text:preDisplayText' in js
    assert 'final_text:$("finalText").value' in js


def test_neutral_condition_hides_countdown_and_guided_condition_shows_it():
    with TestClient(app) as client:
        js = client.get("/static/js/app.js").text

    assert 'if(guidedReflectionActive&&remaining>0)' in js
    assert '$("timer").hidden=!guidedReflectionActive;' in js
    assert "guided_reflection" in js


def test_loading_screen_preserves_explanation_and_offers_recovery():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert 'id="generationHeading"' in page
    assert 'id="generationSpinner"' in page
    assert 'id="generationContinueWithout"' in page
    assert 'Your rating and explanation have been preserved.' in js
    assert 'setTimeout(()=>timeoutController.abort(),90000)' in js
    assert 'void runGeneration()' in js



def test_frontend_uses_editorial_visual_system_and_keeps_task_flow():
    with TestClient(app) as client:
        page = client.get("/").text
        css = client.get("/static/css/app.css").text
        js = client.get("/static/js/app.js").text

    assert "The thinking behind a rating." in page
    assert 'class="hero-art"' in page
    assert "Participant study · Research session" in page
    assert "Rationalizer user-effects study prototype" not in page
    assert "feTurbulence" in css
    assert "radial-gradient" in css
    assert ".site-footer" in css
    assert 'number.className="rating-number"' in js
    assert 'description.className="rating-description"' in js
    assert page.index('id="taskPanel"') < page.index('id="questionArea"')


def test_admin_page_and_assets_are_served_but_admin_data_requires_authentication():
    with TestClient(app) as client:
        page = client.get("/admin")
        js = client.get("/static/js/admin.js")
        status = client.get("/api/admin/status")
        participants = client.get("/api/admin/participants")

    assert page.status_code == 200
    assert "Rationalizer · Researcher dashboard" in page.text
    assert (
        "Participant answers, ratings and task completions are read-only" in page.text
    )
    assert '<script src="/static/js/admin.js" defer></script>' in page.text
    assert js.status_code == 200
    assert "refreshParticipants" in js.text
    assert "/api/admin/participants/" in js.text
    assert status.status_code == 200
    assert status.json()["authenticated"] is False
    assert participants.status_code == 401


def test_frontend_allows_rating_correction_and_previous_task_revision():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert 'id="previousTrial"' in page
    assert 'id="nextTrial"' in page
    assert 'id="reviewResponses"' in page
    assert "rating_submitted" in js
    assert "The 15-second guided reflection interval has started." in js
    assert '"/api/response/revise"' in js
    assert "showTrialAtPosition" in js
    assert "Save response revision" in js


def test_revised_task_bank_records_state_and_objective_goal_separately_from_advancing():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert 'id="taskGoal"' not in page
    assert (
        'id="taskDone" class="task-continue" type="button">Continue to rating</button>'
        in page
    )
    assert "Remove one soup" in js
    assert "remove_from_basket" in js
    assert "The update was clear" not in js
    assert "The update was unclear" not in js
    assert "view_policy_standard" in js and "select_trip_flex" in js
    assert "do_not_reserve_book" in js and "keep_existing_confirmation" in js
    assert "inspect_basket" in js and "basket_total_nok" in js
    assert "form_submission_success" in js and "validation_error" in js
    assert "function evaluateTaskProgress()" in js
    assert "participant_advanced:true,...progress" in js
    assert 'goal_status:achieved?"observed_achieved":"not_observed"' in js
    assert "recorded state:" in js


def test_participant_ui_removes_duplicate_optionality_and_task_helper_copy():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert "There is no need to write anything before continuing." not in page
    assert (
        "Your interactions in this fictional task are recorded as task behavior."
        not in page
    )
    assert 'placeholder="Add your explanation, or leave this blank."' in page
    assert (
        '$("timer").textContent="Task recorded. Select a rating; the explanation is optional."'
        in js
    )


def test_task_decisions_have_persistent_selected_state_and_feedback():
    with TestClient(app) as client:
        js = client.get("/static/js/app.js").text
        css = client.get("/static/css/app.css").text

    assert "function setExclusiveSelection(buttonSelector, selectedAction)" in js
    assert "setExclusiveSelection('[data-action^=\"select_trip_\"]',action)" in js
    assert (
        'setExclusiveSelection(\'[data-action="reserve_book"], [data-action="do_not_reserve_book"]\',action)'
        in js
    )
    assert (
        'setExclusiveSelection(\'[data-action="resend_confirmation"], [data-action="keep_existing_confirmation"]\',action)'
        in js
    )
    assert 'aria-pressed="false"' in js
    assert 'id="reserveReveal" hidden' in js
    assert 'id="resendReveal" hidden' in js
    assert "#taskUI button.is-selected" in css


def test_review_state_restores_library_and_registration_decisions():
    with TestClient(app) as client:
        js = client.get("/static/js/app.js").text

    assert (
        'if($("reserveReveal"))$("reserveReveal").hidden=libraryDecision!=="reserve"'
        in js
    )
    assert (
        'if($("resendReveal"))$("resendReveal").hidden=registrationDecision!=="resend"'
        in js
    )


def test_sequential_reflection_flow_has_no_speculative_generation_or_cancellation():
    with TestClient(app) as client:
        js = client.get("/static/js/app.js").text

    assert "startSpeculativeGeneration" not in js
    assert "cancelSpeculativeGeneration" not in js
    assert "speculativeGenerationId" not in js
    assert 'fetch("/api/generate/commit"' not in js
    assert 'fetch("/api/generate/cancel"' not in js
    assert "void runGeneration();" in js
    assert 'modelInputText=$("own").value;' in js


def test_generation_retry_and_continue_without_suggestions_are_wired():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text

    assert 'id="generationRetry"' in page
    assert 'id="generationContinueWithout"' in page
    assert '$("generationRetry").addEventListener("click"' in js
    assert '$("generationContinueWithout").addEventListener("click"' in js
    assert 'continued_without_suggestions' in js


def test_task_continue_button_has_quiet_initial_and_completed_states():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/js/app.js").text
        css = client.get("/static/css/app.css").text

    assert 'class="task-continue"' in page
    assert "task-continue--ready" not in page
    assert 'id="taskProgressHint"' in page
    assert 'classList.remove("task-continue--ready")' in js
    assert "function updateTaskContinueState()" in js
    assert 'classList.toggle("task-continue--ready",achieved)' in js
    assert "updateTaskContinueState();" in js
    assert 'aria-live="polite"' in page
    assert 'button.task-continue.task-continue--ready' in css
    assert 'textContent="Task completed ✓"' in js
