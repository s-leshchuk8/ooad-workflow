"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts."""
        if amount == 0:
            return {}
        if amount < 0:
            raise CannotDispenseError(f"Cannot dispense {amount}")

        max_notes = min(amount // self.denomination, self.count)
        for take in range(max_notes, -1, -1):
            remainder = amount - take * self.denomination
            if remainder == 0:
                return {self.denomination: take} if take > 0 else {}
            if self.next is not None:
                try:
                    sub_plan = self.next.plan(remainder)
                    result = {self.denomination: take} if take > 0 else {}
                    result.update(sub_plan)
                    return result
                except CannotDispenseError:
                    continue

        raise CannotDispenseError(f"Cannot dispense {amount}")


class ATM:
    """Builds the chain of trays, largest denomination first."""

    def __init__(self, cash: dict[int, int]):
        self._trays: list[Tray] = [
            Tray(denom, count) for denom, count in sorted(cash.items(), reverse=True)
        ]
        for i in range(len(self._trays) - 1):
            self._trays[i].set_next(self._trays[i + 1])

    @property
    def balance(self) -> int:
        return sum(t.denomination * t.count for t in self._trays)

    def notes(self) -> dict[int, int]:
        return {t.denomination: t.count for t in self._trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError("Insufficient funds in ATM")
        if not self._trays:
            raise CannotDispenseError("ATM has no trays")

        dispense_plan = self._trays[0].plan(amount)
        for tray in self._trays:
            used = dispense_plan.get(tray.denomination, 0)
            tray.count -= used

        return dispense_plan
