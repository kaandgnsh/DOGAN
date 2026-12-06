import json
from socket import EAI_AGAIN, gaierror
from types import SimpleNamespace
from urllib.error import URLError

from dogan.adapters.zero_cost import QuotaExhausted
from dogan.cli import main


def test_families_lists_three(capsys):
    assert main(["families"]) == 0
    ids = {f["id"] for f in json.loads(capsys.readouterr().out)}
    assert ids == {"hrd", "hrd-set", "isa", "xfer"}


def test_run_refuses_remote_without_flag_and_bad_params(capsys):
    assert main(["run", "--family", "hrd", "--model", "anthropic:claude-opus-5-5",
                 "--param", "A=3", "--param", "V=3", "--param", "R=1", "--param", "D=1"]) == 2
    assert main(["run", "--family", "hrd", "--model", "ollama:x", "--param", "A=99"]) == 2


def test_verify_detects_tampering(tmp_path, capsys):
    import json as _json

    from dogan.adapters.base import ChatReply
    from dogan.cli import FAMILIES, _episode

    class Scripted:
        spec = "scripted"

        def __init__(self, replies):
            self.replies = list(replies)

        def chat(self, messages):
            return ChatReply(self.replies.pop(0), 1, 1, 0.0)

    gen = FAMILIES["xfer"]
    params = {"S": 3, "A": 2, "Dd": 1}
    inst = gen.sample(params, "v-0")
    client = Scripted(['{"done": true}', _json.dumps({"answers": inst.hidden["answers"]})])
    rec = _episode("xfer", gen, inst, client, 2)
    rec.update(family="xfer", generator_version=gen.version, params=params, seed="v-0",
               instance_id=inst.instance_id)
    good = tmp_path / "good.jsonl"
    good.write_text(_json.dumps(rec) + "\n")
    assert rec["outcome"] == "success" and main(["verify", str(good)]) == 0
    rec["outcome"] = "fail"  # tampered record
    bad = tmp_path / "bad.jsonl"
    bad.write_text(_json.dumps(rec) + "\n")
    assert main(["verify", str(bad)]) == 5


def test_run_resumes_matching_checkpoint_and_rejects_changed_budget(tmp_path, monkeypatch, capsys):
    out = tmp_path / "q2.jsonl"
    completed = []
    pause = True

    def episode(family, gen, inst, client, budget):
        if completed and pause:
            raise QuotaExhausted("test cap")
        completed.append(inst.instance_id)
        return {"outcome": "fail"}

    monkeypatch.setattr("dogan.cli.make_client", lambda *a, **kw: SimpleNamespace(spec="free:test"))
    monkeypatch.setattr("dogan.cli._episode", episode)
    args = ["run", "--family", "hrd", "--model", "free:test", "--param", "A=4", "--param", "V=3",
            "--param", "R=1", "--param", "D=1", "--items", "2", "--out", str(out), "--yes",
            "--json"]
    assert main(args) == 4
    first = out.read_text()
    assert main([*args, "--budget", "9"]) == 2
    assert "budget differs" in capsys.readouterr().err
    assert out.read_text() == first
    pause = False
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["skipped_done"] == 1
    assert len(set(completed)) == 2
    assert [json.loads(line)["split"] for line in out.read_text().splitlines()] == [
        "development", "development",
    ]


def test_run_reports_dns_failure_without_saving_a_partial_episode(tmp_path, monkeypatch, capsys):
    def episode(*args):
        raise URLError(gaierror(EAI_AGAIN, "resolution failed"))

    out = tmp_path / "q2.jsonl"
    monkeypatch.setattr("dogan.cli.make_client", lambda *a, **kw: SimpleNamespace(spec="free:test"))
    monkeypatch.setattr("dogan.cli._episode", episode)
    args = ["run", "--family", "hrd", "--model", "free:test", "--param", "A=3", "--param", "V=3",
            "--param", "R=1", "--param", "D=1", "--out", str(out), "--yes"]
    assert main(args) == 2
    assert "DNS lookup" in capsys.readouterr().err
    assert out.read_bytes() == b""
