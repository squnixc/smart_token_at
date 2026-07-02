from pathlib import Path

from run_smoke import run


def test_smoke_10_assert():
    # Этот тест пойдет только если ты заполнил expected_market в сценарии.
    output = run(
        mode="assert",
        config_path="config.json",
        scenario_path="scenarios/smoke_10bets.json",
    )
    assert Path(output).exists()
