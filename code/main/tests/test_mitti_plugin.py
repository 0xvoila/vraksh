import pytest

from plugins.entry.DocumentToSpacyPlugin import DocumentToSpacyPlugin
from plugins.mitti.MittiPlugin import MittiPlugin
from plugins.summary.SimpleSummary import SummaryPlugin

def test_who_run_action():

    mitti = MittiPlugin()
    mitti.set_verbosity(0)
    entry = DocumentToSpacyPlugin()
    doc = entry.spacy_doc("Ram eats an apple. Amit eats an orange")

    mitti.index(doc)
    doer_id = mitti.who_action(doc[1])
    assert doer_id is not None
    assert entry.get_token_by_id(doc, doer_id).text == "Ram"


    token = entry.get_token_by_text(doc, "eats", 2)
    doer_id_2 = mitti.who_action(token)
    assert doer_id_2 is not None
    assert entry.get_token_by_id(doc, doer_id_2).text == "Amit"


def test_time_of_action():

    mitti = MittiPlugin()
    mitti.set_verbosity(5)
    entry = DocumentToSpacyPlugin()
    spacy_doc = entry.spacy_doc("Monday, Ram eats an apple at 12 PM. Sunday, Amit eats an orange around morning")
    mitti.truncate()
    mitti.index(spacy_doc)

    time = mitti.when_action(entry.get_token_by_text(spacy_doc,"eats", 1), entry.get_token_by_text(spacy_doc, "Ram", 1))
    print("Time is " , time)
    assert time == "Monday at 12 PM", time
        
    time = mitti.when_action(entry.get_token_by_text(spacy_doc,"eats", 2), entry.get_token_by_text(spacy_doc, "Amit", 1))
    print("Time is " , time)
    assert time == "Sunday around morning", time


def test_simple_summary():
    summary_plugin = SummaryPlugin()
    entry = DocumentToSpacyPlugin()
    doc = entry.spacy_doc("Ram eats an apple. Amit eats an orange")
    summary = summary_plugin.simple_summary(doc)
    assert "Ram" in summary
    assert "Amit" in summary
    assert "eats" in summary