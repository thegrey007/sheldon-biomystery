from sheldon.methods.sheldon.loop import SETTLE_KEYS, answer_block_key, answer_key


def test_answer_key_ignores_order_case_and_punctuation():
    assert answer_key("Sample_13, Sample_05") == answer_key("sample_05 ; SAMPLE_13")


def test_answer_key_separates_different_answers():
    assert answer_key("SBS3") != answer_key("SBS5")
    assert answer_key("") == frozenset()


def test_answer_key_cannot_see_a_moved_item():
    before = "Group 1: 4,9,10,12,13\nGroup 2: 1,7,8,11,14\nGroup 3: 2,3,5,6,15"
    after = "Group 1: 4,9,10,12,13\nGroup 2: 3,8,11,14,15\nGroup 3: 1,2,5,6,7"
    assert answer_key(before) == answer_key(after)
    assert answer_block_key(before) != answer_block_key(after)


def test_answer_block_key_ignores_the_explanation_and_formatting():
    assert answer_block_key("root\n\nThe sample is root tissue.") == answer_block_key("Root.\n\nBasis: Salmon TPM.")
    assert answer_key("root\n\nThe sample is root tissue.") != answer_key("Root.\n\nBasis: Salmon TPM.")


def test_answer_block_key_keeps_order():
    assert answer_block_key("Sample_13, Sample_05") != answer_block_key("Sample_05, Sample_13")
    assert answer_block_key("") == ()


def test_settle_keys_default_is_the_token_set():
    assert SETTLE_KEYS["token_set"] is answer_key
