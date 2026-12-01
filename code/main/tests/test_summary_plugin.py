import pytest
from plugins.summary.Summary import SummaryPlugin


def test_summary_plugin():
    summary_plugin = SummaryPlugin()

    text = """Ram wakes up early in the morning. Amit wakes up early too. Ram goes for a walk in the park. Sita goes for a walk with her dog. Amit stays home. Neha drinks coffee at her desk. Ram eats fruits for breakfast. Amit eats fruits. Sita eats eggs for breakfast. Rohan skips breakfast because he is late.

        Ram takes the bus to the office. Neha takes the train to work. Amit drives his car to the office. Rohan rides his bike to college. At work, Ram writes emails. Neha writes emails. Amit works on his computer all morning. Sita teaches math at a local school. Rohan studies science in the library.

        In the afternoon, Ram eats lunch with Amit. They both eat rice. Neha eats a sandwich at her desk. Sita eats her lunch in the school garden. After work, Ram goes to the gym. Amit goes to the market to buy groceries. Neha watches a movie at home. Sita plays cricket with her friends. Rohan plays football in the evening. Finally, everyone eats dinner."""

    summary = summary_plugin.simple_summary(text)
    with open("summary.md", "w", encoding="utf-8") as file:
        file.write(summary)

    assert summary is not None
    