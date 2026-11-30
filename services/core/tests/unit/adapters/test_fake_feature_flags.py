import pytest

from oma_core.adapters.fakes.feature_flags import FakeFeatureFlags
from oma_core.ports.feature_flags import FeatureFlags
from tests.contracts.feature_flags_contract import (
    OFF_FLAG,
    ON_FLAG,
    TARGET_SUBJECT,
    TARGETED_FLAG,
    FeatureFlagsContract,
)


class TestFakeFeatureFlags(FeatureFlagsContract):
    @pytest.fixture
    def flags(self) -> FeatureFlags:
        fake = FakeFeatureFlags()
        fake.enable(ON_FLAG)
        fake.enable(OFF_FLAG)
        fake.disable(OFF_FLAG)
        fake.enable(TARGETED_FLAG, subject=TARGET_SUBJECT)
        return fake


async def test_disabling_a_flag_for_everyone_clears_its_targets() -> None:
    fake = FakeFeatureFlags()
    fake.enable("f", subject="u1")

    fake.disable("f")

    assert not await fake.is_enabled("f", subject="u1")
