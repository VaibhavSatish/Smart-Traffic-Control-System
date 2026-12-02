class FixedTimeController:
    """Fixed-time traffic signal controller with asymmetric splits and time-of-day plans."""

    def __init__(
        self,
        phase0_steps: int = 6,
        phase1_steps: int | None = None,
        night_start_step: int | None = None,
        night_phase0_steps: int = 3,
        night_phase1_steps: int = 3,
    ):
        self.phase0_steps = phase0_steps
        self.phase1_steps = phase1_steps if phase1_steps is not None else phase0_steps
        self.night_start_step = night_start_step
        self.night_phase0_steps = night_phase0_steps
        self.night_phase1_steps = night_phase1_steps

    def get_action(self, step: int) -> int:
        if self.night_start_step is not None and step >= self.night_start_step:
            p0 = self.night_phase0_steps
            p1 = self.night_phase1_steps
        else:
            p0 = self.phase0_steps
            p1 = self.phase1_steps

        cycle_length = p0 + p1
        position = step % cycle_length
        return 0 if position < p0 else 1


def fixed_time_action(
    step: int,
    phase_duration_steps: int = 6,
    phase1_duration_steps: int | None = None,
) -> int:
    """Stateless fixed-time action supporting optional asymmetric phase splits."""
    p1 = phase1_duration_steps if phase1_duration_steps is not None else phase_duration_steps
    cycle_length = phase_duration_steps + p1
    position = step % cycle_length
    return 0 if position < phase_duration_steps else 1
