import pytest

from plugins.entry.DocumentToSpacyPlugin import DocumentToSpacyPlugin
from plugins.mitti.MittiPlugin import MittiPlugin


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
    spacy_doc = entry.spacy_doc("Monday, Ram eats an apple at 12 PM")
    mitti.truncate()
    mitti.index(spacy_doc)

    time = mitti.when_action(spacy_doc[3], spacy_doc[2])
    print("Time is " , time)
    assert time == "Monday at 12 PM", time
        
    # time = mitti.when_action(spacy_doc[11], spacy_doc[10])
    # print("Time is " , time)
    # assert time == "Sunday", time