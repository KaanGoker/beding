from beding import cli, review


def test_model_run_name_carries_the_prompt_version():
    assert cli.model_system("gemma4:e4b-it-qat", "per_type", "v2") == "gemma4_e4b_it_qat-per_type-v2"
    assert cli._run_path(cli.model_system("gemma4:e4b-it-qat", "per_type", "v2"), "dev").name == \
        "gemma4_e4b_it_qat-per_type-v2-dev.jsonl"


def _parsed(monkeypatch, argv, name):
    got = {}
    monkeypatch.setattr(cli, name, lambda a: got.setdefault("a", a))
    cli.main(argv)
    return got["a"]


def test_run_and_review_default_to_the_frozen_setup(monkeypatch):
    for argv, name in ((["run", "model"], "cmd_run"), (["review", "x.txt"], "cmd_review")):
        a = _parsed(monkeypatch, argv, name)
        assert (a.model, a.mode, a.num_ctx, a.prompt) == (
            review.FROZEN_MODEL, review.FROZEN_MODE, review.FROZEN_NUM_CTX, review.FROZEN_PROMPT)
    assert review.FROZEN_PROMPT in review.PROMPTS


def test_prompt_option(monkeypatch):
    a = _parsed(monkeypatch, ["run", "model", "--prompt", "v2", "--split", "dev"], "cmd_run")
    assert a.prompt == "v2" and a.split == "dev"
