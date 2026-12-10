from app.core.middleware import redact_path


def test_invite_token_is_hidden_in_logs() -> None:
    assert (
        redact_path("/api/v1/invitations/s3cret-token/accept")
        == "/api/v1/invitations/[hidden]/accept"
    )


def test_normal_paths_are_unchanged() -> None:
    assert redact_path("/api/v1/health/live") == "/api/v1/health/live"
