"""
Utilities for rst docstrings
============================


This module converts stk's rst docstrings into Markdown, so they can be
rendered with markdown2dash. Sphinx-only roles and directives are given
simple stand-ins, as plain docutils does not know them.
"""

import inspect

from docutils import nodes
from docutils.core import publish_doctree
from docutils.parsers.rst import Directive, directives, roles


def _literal_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    """Render :class:`.Foo` and similar cross-references as inline code."""
    target = text.split("<")[-1].rstrip(">").lstrip("~.")
    if text.startswith("~"):
        target = target.split(".")[-1]
    return [nodes.literal(rawtext, target)], []


for _role in ("class", "meth", "func", "mod", "attr", "obj", "data", "exc", "ref", "doc"):
    roles.register_local_role(_role, _literal_role)


class _CodeDirective(Directive):
    """Turn the directive's content into a code block."""

    has_content = True
    optional_arguments = 1
    final_argument_whitespace = True
    option_spec = None
    classes = []

    def run(self):
        code = "\n".join(self.content)
        return [nodes.literal_block(code, code, classes=list(self.classes))]


class _MoldocDirective(_CodeDirective):
    """A code block marked as moldoc, so it can be dropped after a code block."""

    classes = ["moldoc"]

    def run(self):
        code = _trim_moldoc("\n".join(self.content))
        return [nodes.literal_block(code, code, classes=list(self.classes))]


def _trim_moldoc(code):
    """Drop the moldoc import and the 3D viewer setup, keeping the stk code."""
    lines = []
    for line in code.splitlines():
        if line.startswith("moldoc_display_molecule"):
            break
        if line.strip() != "import moldoc.molecule as molecule":
            lines.append(line)
    return "\n".join(lines).strip()


class _SkipDirective(_CodeDirective):
    def run(self):
        return []


for _directive in ("testcode", "doctest", "code-block", "code", "sourcecode"):
    directives.register_directive(_directive, _CodeDirective)
directives.register_directive("moldoc", _MoldocDirective)
for _directive in ("testsetup", "testcleanup", "testoutput", "toctree", "autosummary"):
    directives.register_directive(_directive, _SkipDirective)


_IGNORED = (nodes.system_message, nodes.comment, nodes.target, nodes.title)


def _inline(node):
    if isinstance(node, nodes.Text):
        return node.astext().replace("\n", " ")
    inner = "".join(_inline(child) for child in node.children)
    if isinstance(node, nodes.emphasis):
        return f"*{inner}*"
    if isinstance(node, nodes.strong):
        return f"**{inner}**"
    if isinstance(node, nodes.literal):
        return f"`{node.astext()}`"
    if isinstance(node, nodes.reference) and node.get("refuri"):
        return f"[{inner}]({node['refuri']})"
    return inner


def _code_block(code):
    return f"```python\n{code}\n```"


def _blocks(node, depth=0):
    out = []
    previous = None
    for child in node.children:
        if isinstance(child, _IGNORED):
            continue
        if isinstance(child, nodes.literal_block):
            # A moldoc right after a code block only repeats it for the
            # 3D viewer, so keep just the code block
            is_moldoc = "moldoc" in child["classes"]
            follows_code = (
                isinstance(previous, nodes.literal_block)
                and "moldoc" not in previous["classes"]
            )
            if not (is_moldoc and follows_code):
                out.append(_code_block(child.astext()))
        elif isinstance(child, nodes.doctest_block):
            out.append(_code_block(child.astext()))
        elif isinstance(child, (nodes.paragraph, nodes.rubric)):
            out.append(_inline(child))
        elif isinstance(child, nodes.line_block):
            # | lines keep their line breaks
            lines = [_inline(line) for line in child.traverse(nodes.line)]
            out.append("\n".join(f"- {line}" for line in lines if line.strip()))
        elif isinstance(child, nodes.section):
            title = child.next_node(nodes.title)
            out.append("#" * min(depth + 3, 6) + " " + _inline(title))
            out += _blocks(child, depth + 1)
        elif isinstance(child, (nodes.bullet_list, nodes.enumerated_list)):
            ordered = isinstance(child, nodes.enumerated_list)
            items = []
            for i, item in enumerate(child.children, 1):
                body = "\n\n".join(_blocks(item, depth)).replace("\n", "\n   ")
                items.append(f"{i}. {body}" if ordered else f"- {body}")
            out.append("\n".join(items))
        elif isinstance(child, nodes.definition_list):
            for item in child.children:
                out.append(f"**{_inline(item.next_node(nodes.term))}**")
                out += _blocks(item.next_node(nodes.definition), depth)
        elif isinstance(child, nodes.field_list):
            for field in child.children:
                out.append(f"**{_inline(field[0])}**")
                out += _blocks(field[1], depth)
        elif isinstance(child, nodes.Admonition):
            body = "\n\n".join(_blocks(child, depth)).replace("\n", "\n> ")
            out.append(f"> **{child.tagname.capitalize()}**\n>\n> {body}")
        else:
            # block_quote, container, compound, etc.: keep their contents
            out += _blocks(child, depth)
        previous = child
    return out


def rst_to_markdown(docstring):
    """Convert an rst docstring into Markdown."""
    tree = publish_doctree(
        inspect.cleandoc(docstring or ""),
        settings_overrides={"report_level": 5, "halt_level": 5},
    )
    return "\n\n".join(block for block in _blocks(tree) if block.strip())
