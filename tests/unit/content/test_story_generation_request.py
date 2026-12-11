"""Offline unit tests for the story generation request model.

Pure Pydantic: no database, Redis, service or network. These assert the
defaults and validation rules the live story route relies on, by constructing
the model rather than re-encoding its rules.
"""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from services.content.models import (
    StoryCharacter,
    StoryGenerationRequest,
    StoryLength,
    TargetAudience,
)

pytestmark = pytest.mark.unit


def _minimal_character() -> dict:
    return {"name": "Robin", "relationship": "friend"}


def test_defaults_applied_with_only_required_fields():
    request = StoryGenerationRequest(
        user_id=uuid4(),
        story_length=StoryLength.QUICK,
    )

    assert request.target_audience == TargetAudience.PRESCHOOL
    assert request.is_bedtime_story is False
    assert request.include_images is False
    assert request.characters == []
    assert request.custom_prompt is None
    assert request.session_id is None


def test_too_many_characters_rejected():
    with pytest.raises(ValidationError):
        StoryGenerationRequest(
            user_id=uuid4(),
            story_length=StoryLength.QUICK,
            characters=[_minimal_character() for _ in range(9)],
        )


def test_max_characters_accepted():
    request = StoryGenerationRequest(
        user_id=uuid4(),
        story_length=StoryLength.QUICK,
        characters=[_minimal_character() for _ in range(8)],
    )

    assert len(request.characters) == 8


def test_custom_prompt_over_max_length_rejected():
    with pytest.raises(ValidationError):
        StoryGenerationRequest(
            user_id=uuid4(),
            story_length=StoryLength.QUICK,
            custom_prompt="x" * 1001,
        )


def test_well_formed_birth_date_accepted():
    character = StoryCharacter(
        name="Robin",
        relationship="friend",
        birth_date="2020-01-01",
    )

    assert character.birth_date == "2020-01-01"


def test_ill_formed_birth_date_rejected():
    with pytest.raises(ValidationError):
        StoryCharacter(
            name="Robin",
            relationship="friend",
            birth_date="01-2020",
        )
