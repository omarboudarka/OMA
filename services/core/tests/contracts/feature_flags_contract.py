"""Behaviour every FeatureFlags adapter must have.

Subclass and provide the `flags` fixture, configured so that `ON_FLAG` is on for everyone,
`OFF_FLAG` is off for everyone, and `TARGETED_FLAG` is on only for `TARGET_SUBJECT`.
The suite only reads, so fixed names are safe on a shared backend as long as the setup is
idempotent (upsert the three flags).
"""

import pytest

from oma_core.ports.feature_flags import FeatureFlags

ON_FLAG = "contract.on"
OFF_FLAG = "contract.off"
TARGETED_FLAG = "contract.targeted"
TARGET_SUBJECT = "contract-user-in"
OTHER_SUBJECT = "contract-user-out"


class FeatureFlagsContract:
    @pytest.fixture
    def flags(self) -> FeatureFlags:
        raise NotImplementedError("subclasses provide the adapter under test")

    async def test_a_flag_on_for_everyone(self, flags: FeatureFlags) -> None:
        assert await flags.is_enabled(ON_FLAG)
        assert await flags.is_enabled(ON_FLAG, subject=OTHER_SUBJECT)

    async def test_a_flag_off_for_everyone(self, flags: FeatureFlags) -> None:
        assert not await flags.is_enabled(OFF_FLAG)
        assert not await flags.is_enabled(OFF_FLAG, subject=TARGET_SUBJECT)

    async def test_a_targeted_flag_is_on_only_for_its_subject(self, flags: FeatureFlags) -> None:
        assert await flags.is_enabled(TARGETED_FLAG, subject=TARGET_SUBJECT)
        assert not await flags.is_enabled(TARGETED_FLAG, subject=OTHER_SUBJECT)
        assert not await flags.is_enabled(TARGETED_FLAG)

    async def test_an_unknown_flag_is_off(self, flags: FeatureFlags) -> None:
        assert not await flags.is_enabled("contract.no-such-flag", subject=TARGET_SUBJECT)
