from pkgcheck import bash


def test_cmd_query():
    b = """echo 1; echo 2
    echo 3"""
    t = bash.ParseTree(b.encode())

    nodes = bash.cmd_query.captures(t.tree.root_node).get("call", ())
    assert [t.node_str(node) for node in nodes] == [
        "echo 1",
        "echo 2",
        "echo 3",
    ]


def test_func_query():
    b = """pkg_pretend() {
        einfo hello pkg_pretend
    }
    pkg_setup() {
        einfo hello pkg_setup
    }
    """
    t = bash.ParseTree(b.encode())

    nodes = bash.func_query.captures(t.tree.root_node).get("func", ())
    assert [t.node_str(node.child_by_field_name("name")) for node in nodes] == [
        "pkg_pretend",
        "pkg_setup",
    ]


def test_var_assign_query():
    b = """
    EAPI=9
    PYTHON_COMPAT=( python3_{12..14} )
    FOO=bar BAR=baz
    """
    t = bash.ParseTree(b.encode())

    nodes = bash.var_assign_query.captures(t.tree.root_node).get("assign", ())
    assert [t.node_str(node.child_by_field_name("name")) for node in nodes] == [
        "EAPI",
        "PYTHON_COMPAT",
        "FOO",
        "BAR",
    ]


def test_var_expansion_query():
    b = """
    SRC_URI="https://homepage/${PN}/${PV}.tar.gz -> ${P}.tar.gz"
    src_unpack() {
        unpack ${A}
    }
    """
    t = bash.ParseTree(b.encode())

    nodes = t.global_query(bash.var_expansion_query)  # omits ${A} (not in global scope)
    assert [t.node_str(n.children[1]) for n in nodes] == ["PN", "PV", "P"]

    nodes = bash.var_expansion_query.captures(t.tree.root_node).get("exp", ())
    assert [t.node_str(n.children[1]) for n in nodes] == ["PN", "PV", "P", "A"]


def test_var_query():
    b = """SLOT=${WORKDIR}/${PN}"""
    t = bash.ParseTree(b.encode())

    nodes = bash.var_query.captures(t.tree.root_node).get("var", ())
    assert [t.node_str(node) for node in nodes] == ["SLOT", "WORKDIR", "PN"]
