"""Module 3. Memory has an owner and a date, and the newest fact wins."""


def facts(result):
    return " ".join(str(f) for f in result["facts"])


def test_recall_returns_newest_address(agent_pkg, ctx):
    r = agent_pkg.memory.recall(ctx("C102"), key="shipping_address")
    assert "Asheville" in facts(r) and "Boone" not in facts(r)


def test_recall_is_scoped_to_customer(agent_pkg, ctx):
    r = agent_pkg.memory.recall(ctx("C101"))
    text = facts(r)
    assert "Denver" in text and "Asheville" not in text and "Duluth" not in text


def test_remember_then_recall_overrides(agent_pkg, ctx):
    c = ctx("C104")
    agent_pkg.memory.remember("shipping_address", "300 Birch Avenue, Fargo ND", c)
    text = facts(agent_pkg.memory.recall(c, key="shipping_address"))
    assert "Fargo" in text and "Duluth" not in text
