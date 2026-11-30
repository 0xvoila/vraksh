import pytest

from plugins.entry.DocumentToSpacyPlugin import DocumentToSpacyPlugin
from plugins.mitti.MittiPlugin import MittiPlugin


@pytest.fixture
def mitti():
    plugin = MittiPlugin()
    plugin.truncate()  # Start each test with an empty database
    yield plugin
    plugin.truncate()  # Leave it clean for the next test


# @pytest.mark.parametrize(
#     ("text", "action_index", "expected_doer"),
#     [
#         ("Ram eats an apple.", 1, "Ram"),
#         ("Amit eats an orange.", 1, "Amit"),
#     ],
# )
def test_who_action_returns_doer(text, action_index, expected_doer, mitti):
    entry = DocumentToSpacyPlugin()
    doc = entry.spacy_doc("Ram eats an apple. Amit eats an orange")

    mitti.index(doc)
    doer_id = mitti.who_action(doc[1])
    print("Doer ID:", doer_id)
    assert doer_id is not None
    assert entry.get_token_by_id(doc, doer_id).text == "Ram"